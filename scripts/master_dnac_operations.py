#!/usr/bin/env python3
"""
Master DNAC Operations Script
Operates across all controllers defined in config/controllers.yaml

Usage:
  python3 scripts/master_dnac_operations.py inventory
  python3 scripts/master_dnac_operations.py assign --device-ip 9.3.140.16 --site-name "Dallas" --controller DNAC_VA
  python3 scripts/master_dnac_operations.py verify
  python3 scripts/master_dnac_operations.py sites --controller DNAC_1
"""
import os
import sys
import yaml
import requests
import urllib3
import argparse
from typing import Dict, List, Any, Optional
from datetime import datetime
import concurrent.futures
from threading import Lock

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

CONFIG_PATH = os.path.join("config", "controllers.yaml")
print_lock = Lock()

def safe_print(message: str) -> None:
    """Thread-safe print"""
    with print_lock:
        print(message)

def load_controllers_config() -> List[Dict[str, Any]]:
    """Load controllers from config file"""
    if not os.path.exists(CONFIG_PATH):
        raise FileNotFoundError(f"Config file '{CONFIG_PATH}' not found")
    
    with open(CONFIG_PATH, "r") as f:
        config = yaml.safe_load(f)
    
    return config.get("dnac", [])

def get_token(host: str, username: str, password: str) -> Optional[str]:
    """Get authentication token from DNAC"""
    try:
        url = f"https://{host}/dna/system/api/v1/auth/token"
        response = requests.post(url, auth=(username, password), verify=False, timeout=15)
        response.raise_for_status()
        return response.json().get("Token")
    except Exception as e:
        return None

def dnac_get(host: str, token: str, path: str, timeout: int = 30) -> Optional[Any]:
    """Make GET request to DNAC API"""
    try:
        url = f"https://{host}{path}"
        headers = {"X-Auth-Token": token}
        response = requests.get(url, headers=headers, verify=False, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except Exception:
        return None

def dnac_post(host: str, token: str, path: str, payload: Dict[str, Any], timeout: int = 30) -> Optional[Any]:
    """Make POST request to DNAC API"""
    try:
        url = f"https://{host}{path}"
        headers = {"X-Auth-Token": token, "Content-Type": "application/json"}
        response = requests.post(url, headers=headers, json=payload, verify=False, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except Exception:
        return None

def get_controller_inventory(controller: Dict[str, Any]) -> Dict[str, Any]:
    """Get inventory from a single controller"""
    name = controller.get("name")
    host = controller.get("host")
    username = controller.get("username")
    password = controller.get("password")
    
    result = {
        "controller": name,
        "host": host,
        "status": "error",
        "devices": [],
        "device_count": 0,
        "sites": {},
        "error": None
    }
    
    try:
        # Get token
        token = get_token(host, username, password)
        if not token:
            result["error"] = "Authentication failed"
            return result
        
        # Get sites for mapping
        sites_data = dnac_get(host, token, "/dna/intent/api/v1/site")
        if sites_data:
            sites_list = sites_data.get("response", [])
            result["sites"] = {s.get("id"): s.get("siteHierarchy") or s.get("name") for s in sites_list if s.get("id")}
        
        # Get devices
        devices_data = dnac_get(host, token, "/dna/intent/api/v1/network-device")
        if devices_data:
            devices_list = devices_data.get("response", [])
            result["devices"] = [
                {
                    "hostname": d.get("hostname") or d.get("name") or "-",
                    "mgmt_ip": d.get("managementIpAddress") or d.get("managementIpV4Address") or "-",
                    "platform": d.get("platformId") or d.get("type") or "-",
                    "reachable": d.get("reachabilityStatus") or "-",
                    "site": result["sites"].get(d.get("siteId"), "-"),
                    "site_id": d.get("siteId"),
                    "device_id": d.get("id")
                }
                for d in devices_list
            ]
            result["device_count"] = len(result["devices"])
            result["status"] = "success"
        else:
            result["error"] = "Failed to fetch devices"
            
    except Exception as e:
        result["error"] = str(e)
    
    return result

def assign_device_to_site(controller: Dict[str, Any], device_ip: str, site_name: str) -> Dict[str, Any]:
    """Assign a device to a site on a specific controller"""
    name = controller.get("name")
    host = controller.get("host")
    username = controller.get("username")
    password = controller.get("password")
    
    result = {
        "controller": name,
        "host": host,
        "device_ip": device_ip,
        "site_name": site_name,
        "status": "error",
        "message": "",
        "error": None
    }
    
    try:
        # Get token
        token = get_token(host, username, password)
        if not token:
            result["error"] = "Authentication failed"
            return result
        
        # Get device by IP
        device_data = dnac_get(host, token, f"/dna/intent/api/v1/network-device/ip-address/{device_ip}")
        if not device_data or not device_data.get("response"):
            result["error"] = f"Device with IP {device_ip} not found"
            return result
        
        device_id = device_data["response"].get("id")
        if not device_id:
            result["error"] = "Device ID not found"
            return result
        
        # Get site by name
        sites_data = dnac_get(host, token, "/dna/intent/api/v1/site")
        if not sites_data:
            result["error"] = "Failed to fetch sites"
            return result
        
        site_id = None
        for site in sites_data.get("response", []):
            if site.get("name") == site_name or site.get("siteHierarchy") == site_name:
                site_id = site.get("id")
                break
        
        if not site_id:
            result["error"] = f"Site '{site_name}' not found"
            return result
        
        # Assign device to site using correct API endpoint
        payload = {"deviceId": [device_id]}
        assign_result = dnac_post(host, token, f"/dna/intent/api/v1/site/{site_id}/assignDevices", payload)
        
        if assign_result:
            result["status"] = "success"
            result["message"] = f"Device {device_ip} assigned to site '{site_name}'"
        else:
            result["error"] = "Assignment API call failed"
            
    except Exception as e:
        result["error"] = str(e)
    
    return result

def verify_controller(controller: Dict[str, Any]) -> Dict[str, Any]:
    """Run basic verification checks on a controller"""
    name = controller.get("name")
    host = controller.get("host")
    username = controller.get("username")
    password = controller.get("password")
    
    result = {
        "controller": name,
        "host": host,
        "status": "error",
        "checks": {},
        "error": None
    }
    
    try:
        # Get token
        token = get_token(host, username, password)
        if not token:
            result["error"] = "Authentication failed"
            return result
        
        checks = {}
        
        # Check devices
        devices_data = dnac_get(host, token, "/dna/intent/api/v1/network-device")
        if devices_data:
            devices = devices_data.get("response", [])
            reachable = [d for d in devices if d.get("reachabilityStatus") == "Reachable"]
            checks["devices"] = {
                "total": len(devices),
                "reachable": len(reachable),
                "status": "pass" if len(reachable) > 0 else "warn"
            }
        
        # Check sites
        sites_data = dnac_get(host, token, "/dna/intent/api/v1/site")
        if sites_data:
            sites = sites_data.get("response", [])
            checks["sites"] = {
                "total": len(sites),
                "status": "pass" if len(sites) > 0 else "warn"
            }
        
        # Check discoveries
        discoveries_data = dnac_get(host, token, "/dna/intent/api/v1/discovery")
        if discoveries_data:
            discoveries = discoveries_data.get("response", [])
            active = [d for d in discoveries if d.get("discoveryStatus") == "Active"]
            checks["discoveries"] = {
                "total": len(discoveries),
                "active": len(active),
                "status": "pass" if len(active) > 0 else "warn"
            }
        
        result["checks"] = checks
        result["status"] = "success"
        
    except Exception as e:
        result["error"] = str(e)
    
    return result

def cmd_inventory(args) -> None:
    """Get inventory from all controllers"""
    controllers = load_controllers_config()
    
    if args.controller:
        controllers = [c for c in controllers if c.get("name") == args.controller]
        if not controllers:
            print(f"❌ Controller '{args.controller}' not found")
            return
    
    print(f"🔍 Getting inventory from {len(controllers)} controller(s)...")
    print("=" * 100)
    
    # Use threading for parallel requests
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        future_to_controller = {executor.submit(get_controller_inventory, ctrl): ctrl for ctrl in controllers}
        
        for future in concurrent.futures.as_completed(future_to_controller):
            result = future.result()
            
            if result["status"] == "success":
                safe_print(f"\n✅ {result['controller']} ({result['host']}) - {result['device_count']} devices")
                safe_print("-" * 80)
                safe_print(f"{'Hostname':<30} {'Mgmt IP':<16} {'Platform':<16} {'Reachable':<12} {'Site'}")
                safe_print("-" * 80)
                
                for device in result["devices"][:10]:  # Show first 10 devices
                    safe_print(f"{device['hostname']:<30} {device['mgmt_ip']:<16} {device['platform']:<16} {device['reachable']:<12} {device['site']}")
                
                if result['device_count'] > 10:
                    safe_print(f"... and {result['device_count'] - 10} more devices")
            else:
                safe_print(f"\n❌ {result['controller']} ({result['host']}) - {result.get('error', 'Unknown error')}")

def cmd_assign(args) -> None:
    """Assign device to site"""
    controllers = load_controllers_config()
    
    if not args.controller:
        print("❌ --controller is required for assignment")
        return
    
    controller = next((c for c in controllers if c.get("name") == args.controller), None)
    if not controller:
        print(f"❌ Controller '{args.controller}' not found")
        return
    
    print(f"🔄 Assigning device {args.device_ip} to site '{args.site_name}' on {args.controller}...")
    
    result = assign_device_to_site(controller, args.device_ip, args.site_name)
    
    if result["status"] == "success":
        print(f"✅ {result['message']}")
    else:
        print(f"❌ Assignment failed: {result.get('error', 'Unknown error')}")

def cmd_verify(args) -> None:
    """Verify all controllers"""
    controllers = load_controllers_config()
    
    if args.controller:
        controllers = [c for c in controllers if c.get("name") == args.controller]
        if not controllers:
            print(f"❌ Controller '{args.controller}' not found")
            return
    
    print(f"🔍 Verifying {len(controllers)} controller(s)...")
    print("=" * 80)
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        future_to_controller = {executor.submit(verify_controller, ctrl): ctrl for ctrl in controllers}
        
        for future in concurrent.futures.as_completed(future_to_controller):
            result = future.result()
            
            if result["status"] == "success":
                checks = result["checks"]
                safe_print(f"\n✅ {result['controller']} ({result['host']})")
                safe_print(f"  🔌 Devices: {checks.get('devices', {}).get('reachable', 0)}/{checks.get('devices', {}).get('total', 0)} reachable")
                safe_print(f"  🏢 Sites: {checks.get('sites', {}).get('total', 0)} configured")
                safe_print(f"  🔍 Discoveries: {checks.get('discoveries', {}).get('active', 0)}/{checks.get('discoveries', {}).get('total', 0)} active")
            else:
                safe_print(f"\n❌ {result['controller']} ({result['host']}) - {result.get('error', 'Unknown error')}")

def cmd_sites(args) -> None:
    """List sites from controller(s)"""
    controllers = load_controllers_config()
    
    if args.controller:
        controllers = [c for c in controllers if c.get("name") == args.controller]
        if not controllers:
            print(f"❌ Controller '{args.controller}' not found")
            return
    
    for controller in controllers:
        name = controller.get("name")
        host = controller.get("host")
        username = controller.get("username")
        password = controller.get("password")
        
        print(f"\n🏢 Sites from {name} ({host}):")
        print("-" * 60)
        
        try:
            token = get_token(host, username, password)
            if not token:
                print("❌ Authentication failed")
                continue
            
            sites_data = dnac_get(host, token, "/dna/intent/api/v1/site")
            if sites_data:
                sites = sites_data.get("response", [])
                for site in sorted(sites, key=lambda s: s.get("name", ""))[:20]:  # Show first 20
                    name_display = site.get("name") or "-"
                    hierarchy = site.get("siteHierarchy") or "-"
                    print(f"  {name_display:<25} ({hierarchy})")
                
                if len(sites) > 20:
                    print(f"  ... and {len(sites) - 20} more sites")
            else:
                print("❌ Failed to fetch sites")
        except Exception as e:
            print(f"❌ Error: {e}")

def main():
    parser = argparse.ArgumentParser(description="Master DNAC Operations across all controllers")
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Inventory command
    inventory_parser = subparsers.add_parser("inventory", help="Get device inventory from controllers")
    inventory_parser.add_argument("--controller", help="Specific controller name (DNAC_1, DNAC_2, DNAC_3, DNAC_VA)")
    
    # Assignment command
    assign_parser = subparsers.add_parser("assign", help="Assign device to site")
    assign_parser.add_argument("--controller", required=True, help="Specific controller name (DNAC_1, DNAC_2, DNAC_3, DNAC_VA)")
    assign_parser.add_argument("--device-ip", required=True, help="Device management IP")
    assign_parser.add_argument("--site-name", required=True, help="Target site name")
    
    # Verification command
    verify_parser = subparsers.add_parser("verify", help="Verify controller health")
    verify_parser.add_argument("--controller", help="Specific controller name (DNAC_1, DNAC_2, DNAC_3, DNAC_VA)")
    
    # Sites command
    sites_parser = subparsers.add_parser("sites", help="List sites from controllers")
    sites_parser.add_argument("--controller", help="Specific controller name (DNAC_1, DNAC_2, DNAC_3, DNAC_VA)")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        if args.command == "inventory":
            cmd_inventory(args)
        elif args.command == "assign":
            cmd_assign(args)
        elif args.command == "verify":
            cmd_verify(args)
        elif args.command == "sites":
            cmd_sites(args)
    except KeyboardInterrupt:
        print("\n⏹️  Operation cancelled")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
