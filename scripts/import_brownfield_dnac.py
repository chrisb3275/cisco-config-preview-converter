#!/usr/bin/env python3
"""
Brownfield importer for Catalyst Center (DNAC):
- Reads multiple controllers from config/controllers.yaml (not committed)
- Exports current state to YAML under data/nac/<controller_name>/
  - sites_raw.nac.yaml
  - devices_raw.nac.yaml
  - discoveries_raw.nac.yaml
  - template_projects_raw.nac.yaml

This produces raw YAML snapshots you can commit and then refine into NaC-managed models.
"""
from __future__ import annotations
import os
import sys
import yaml
import requests
import urllib3
from typing import Any, Dict, List
from datetime import datetime

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

CONFIG_PATH = os.path.join("config", "controllers.yaml")
OUTPUT_ROOT = os.path.join("data", "nac")


def load_config(path: str) -> Dict[str, Any]:
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Config file '{path}' not found. Create it based on config/controllers.yaml.sample"
        )
    with open(path, "r") as f:
        return yaml.safe_load(f) or {}


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def now_iso() -> str:
    return datetime.utcnow().isoformat() + "Z"


# -------- DNAC API helpers --------

def dnac_token(host: str, username: str, password: str) -> str:
    url = f"https://{host}/dna/system/api/v1/auth/token"
    r = requests.post(url, auth=(username, password), verify=False, timeout=20)
    r.raise_for_status()
    return r.json().get("Token")


def dnac_get(host: str, token: str, path: str) -> Any:
    url = f"https://{host}{path}"
    headers = {"X-Auth-Token": token}
    r = requests.get(url, headers=headers, verify=False, timeout=60)
    r.raise_for_status()
    try:
        return r.json()
    except Exception:
        return r.text


def export_yaml(path: str, data: Any) -> None:
    with open(path, "w") as f:
        yaml.safe_dump(data, f, sort_keys=False, default_flow_style=False)


# -------- Main logic --------

def import_dnac_controller(ctrl: Dict[str, Any]) -> Dict[str, Any]:
    name = ctrl.get("name") or ctrl.get("host")
    host = ctrl["host"]
    username = ctrl.get("username")
    password = ctrl.get("password")

    print(f"\n==> Importing DNAC '{name}' ({host})")
    token = dnac_token(host, username, password)

    # Fetch sites
    sites = dnac_get(host, token, "/dna/intent/api/v1/site")
    sites_list = sites.get("response", []) if isinstance(sites, dict) else []
    # Build maps for site name and site hierarchy
    site_hierarchy_to_id: Dict[str, str] = {}
    site_name_to_id: Dict[str, str] = {}
    for s in sites_list:
        sid = s.get("id")
        hier = s.get("siteHierarchy") or ""
        name = s.get("name") or ""
        if sid:
            if hier:
                site_hierarchy_to_id[hier] = sid
            if name:
                site_name_to_id[name] = sid

    # Fetch devices
    devices = dnac_get(host, token, "/dna/intent/api/v1/network-device")
    devices_list = devices.get("response", []) if isinstance(devices, dict) else []

    # Fetch discoveries
    discoveries = dnac_get(host, token, "/dna/intent/api/v1/discovery")
    discoveries_list = discoveries.get("response", []) if isinstance(discoveries, dict) else []

    # Fetch template projects
    template_projects = dnac_get(host, token, "/dna/intent/api/v2/template-programmer/project")
    # v2 returns a list (or dict on error); normalize to list
    template_projects_list = template_projects if isinstance(template_projects, list) else []

    # Attempt to fetch global credentials (flattened summary)
    credentials_raw: Any = None
    credential_name_to_id: Dict[str, str] = {}
    try:
        credentials_raw = dnac_get(host, token, "/dna/intent/api/v1/global-credential")
        # Structure can be {"response": {"cliCredential": [...], "snmpV2cRead": [...], ...}}
        resp = credentials_raw.get("response", {}) if isinstance(credentials_raw, dict) else {}
        for cred_type, arr in resp.items():
            if isinstance(arr, list):
                for c in arr:
                    # Prefer 'description' as a human-friendly name, else 'username', else 'id'
                    key = c.get("description") or c.get("username") or c.get("id")
                    val = c.get("id")
                    if key and val:
                        # include type suffix to reduce collisions
                        credential_name_to_id[f"{key}"] = val
    except Exception:
        pass

    # Prepare output directory
    out_dir = os.path.join(OUTPUT_ROOT, name)
    ensure_dir(out_dir)

    # Add metadata wrappers
    export_yaml(os.path.join(out_dir, "sites_raw.nac.yaml"), {
        "metadata": {"controller": name, "host": host, "exported_at": now_iso()},
        "items": sites_list,
    })
    export_yaml(os.path.join(out_dir, "site_hierarchy_to_id.nac.yaml"), site_hierarchy_to_id)
    export_yaml(os.path.join(out_dir, "site_name_to_id.nac.yaml"), site_name_to_id)
    export_yaml(os.path.join(out_dir, "devices_raw.nac.yaml"), {
        "metadata": {"controller": name, "host": host, "exported_at": now_iso()},
        "items": [
            {
                "id": d.get("id"),
                "hostname": d.get("hostname") or d.get("name"),
                "managementIpAddress": d.get("managementIpAddress") or d.get("managementIpV4Address"),
                "platformId": d.get("platformId"),
                "family": d.get("family"),
                "type": d.get("type"),
                "serialNumber": d.get("serialNumber"),
                "softwareVersion": d.get("softwareVersion"),
                "reachabilityStatus": d.get("reachabilityStatus"),
                "siteId": d.get("siteId"),
            }
            for d in devices_list
        ],
    })
    export_yaml(os.path.join(out_dir, "discoveries_raw.nac.yaml"), {
        "metadata": {"controller": name, "host": host, "exported_at": now_iso()},
        "items": discoveries_list,
    })
    export_yaml(os.path.join(out_dir, "template_projects_raw.nac.yaml"), {
        "metadata": {"controller": name, "host": host, "exported_at": now_iso()},
        "items": template_projects_list,
    })
    if credentials_raw is not None:
        export_yaml(os.path.join(out_dir, "global_credentials_raw.nac.yaml"), credentials_raw)
    if credential_name_to_id:
        export_yaml(os.path.join(out_dir, "credential_name_to_id.nac.yaml"), credential_name_to_id)

    summary = {
        "controller": name,
        "host": host,
        "counts": {
            "sites": len(sites_list),
            "devices": len(devices_list),
            "discoveries": len(discoveries_list),
            "template_projects": len(template_projects_list),
        },
        "output_dir": out_dir,
    }
    print(
        f"Exported to {out_dir}: sites={summary['counts']['sites']}, "
        f"devices={summary['counts']['devices']}, discoveries={summary['counts']['discoveries']}, "
        f"template_projects={summary['counts']['template_projects']}"
    )
    return summary


def main() -> int:
    try:
        cfg = load_config(CONFIG_PATH)
    except Exception as e:
        print(f"❌ {e}")
        return 1

    dnac_entries: List[Dict[str, Any]] = cfg.get("dnac", [])
    if not dnac_entries:
        print("⚠️  No 'dnac' entries in config/controllers.yaml")
        return 1

    all_summaries: List[Dict[str, Any]] = []
    for entry in dnac_entries:
        try:
            summary = import_dnac_controller(entry)
            all_summaries.append(summary)
        except Exception as e:
            print(f"❌ Failed to import {entry.get('name') or entry.get('host')}: {e}")

    print("\n=== Brownfield Import Summary ===")
    for s in all_summaries:
        print(
            f"- {s['controller']} ({s['host']}): "
            f"sites={s['counts']['sites']}, devices={s['counts']['devices']}, "
            f"discoveries={s['counts']['discoveries']}, template_projects={s['counts']['template_projects']} -> {s['output_dir']}"
        )

    return 0 if all_summaries else 1


if __name__ == "__main__":
    sys.exit(main())
