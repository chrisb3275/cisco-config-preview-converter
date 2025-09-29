#!/usr/bin/env python3
"""
List Catalyst Center (DNAC) inventory: hostname, management IP, platform, reachability, and site.
Reads DNAC_HOST, DNAC_USERNAME, DNAC_PASSWORD from environment variables with lab-safe defaults.
"""
import os
import sys
import requests
import urllib3
from typing import Dict, Any, List

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def get_env() -> Dict[str, str]:
    return {
        "host": os.getenv("DNAC_HOST", "198.18.129.100"),
        "username": os.getenv("DNAC_USERNAME", "admin"),
        "password": os.getenv("DNAC_PASSWORD", "C1sco12345"),
    }


def get_token(host: str, username: str, password: str) -> str:
    url = f"https://{host}/dna/system/api/v1/auth/token"
    resp = requests.post(url, auth=(username, password), verify=False, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    return data.get("Token")


def get_sites_map(host: str, token: str) -> Dict[str, str]:
    """Return a map of siteId -> human-readable name (prefer hierarchy if available)."""
    headers = {"X-Auth-Token": token}
    url = f"https://{host}/dna/intent/api/v1/site"
    resp = requests.get(url, headers=headers, verify=False, timeout=20)
    resp.raise_for_status()
    payload = resp.json()
    result: Dict[str, str] = {}
    # Payload often is {"response": [ {"id": ..., "name": ..., "siteHierarchy": ...}, ... ]}
    for site in payload.get("response", []):
        sid = site.get("id")
        name = site.get("siteHierarchy") or site.get("name") or "<unknown>"
        if sid:
            result[sid] = name
    return result


def get_devices(host: str, token: str) -> List[Dict[str, Any]]:
    headers = {"X-Auth-Token": token}
    url = f"https://{host}/dna/intent/api/v1/network-device"
    resp = requests.get(url, headers=headers, verify=False, timeout=30)
    resp.raise_for_status()
    payload = resp.json()
    return payload.get("response", [])


def main() -> int:
    try:
        cfg = get_env()
        token = get_token(cfg["host"], cfg["username"], cfg["password"])
    except Exception as e:
        print(f"❌ Authentication failed: {e}")
        return 1

    try:
        sites = get_sites_map(cfg["host"], token)
    except Exception:
        sites = {}

    try:
        devices = get_devices(cfg["host"], token)
    except Exception as e:
        print(f"❌ Failed to get devices: {e}")
        return 1

    # Print a simple table
    headers = ["Hostname", "Mgmt IP", "Platform", "Reachable", "Site"]
    print("\nCatalyst Center Inventory")
    print("=" * 80)
    print(f"{headers[0]:<28} {headers[1]:<16} {headers[2]:<16} {headers[3]:<10} {headers[4]}")
    print("-" * 80)

    for d in devices:
        hostname = d.get("hostname") or d.get("name") or "-"
        mgmt_ip = d.get("managementIpAddress") or d.get("managementIpV4Address") or "-"
        platform = d.get("platformId") or d.get("type") or "-"
        reachable = d.get("reachabilityStatus") or "-"
        site_name = sites.get(d.get("siteId"), "-")
        print(f"{hostname:<28} {mgmt_ip:<16} {platform:<16} {reachable:<10} {site_name}")

    print("-" * 80)
    print(f"Total devices: {len(devices)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
