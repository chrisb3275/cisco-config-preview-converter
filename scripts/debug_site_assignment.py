#!/usr/bin/env python3
"""
Debug site assignment - shows detailed API responses
"""
import os
import sys
import requests
import urllib3
import json

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def get_token(host, username, password):
    url = f"https://{host}/dna/system/api/v1/auth/token"
    response = requests.post(url, auth=(username, password), verify=False, timeout=15)
    response.raise_for_status()
    return response.json().get("Token")

def debug_device_assignment():
    host = "10.122.127.124"
    username = "admin"
    password = "CXlabs.123"
    device_ip = "9.3.140.16"
    site_name = "Dallas"
    
    print(f"🔍 Debugging assignment of {device_ip} to {site_name}")
    print("=" * 60)
    
    # Get token
    print("1. Getting authentication token...")
    token = get_token(host, username, password)
    print(f"   ✅ Got token: {token[:20]}...")
    
    # Get device details
    print(f"\n2. Looking up device by IP {device_ip}...")
    device_url = f"https://{host}/dna/intent/api/v1/network-device/ip-address/{device_ip}"
    headers = {"X-Auth-Token": token}
    
    device_response = requests.get(device_url, headers=headers, verify=False, timeout=20)
    print(f"   Status: {device_response.status_code}")
    
    if device_response.status_code == 200:
        device_data = device_response.json()
        print(f"   Device found: {json.dumps(device_data, indent=2)}")
        device_id = device_data.get("response", {}).get("id")
        current_site_id = device_data.get("response", {}).get("siteId")
        print(f"   Device ID: {device_id}")
        print(f"   Current Site ID: {current_site_id}")
    else:
        print(f"   ❌ Device not found: {device_response.text}")
        return
    
    # Get site details
    print(f"\n3. Looking up site '{site_name}'...")
    sites_url = f"https://{host}/dna/intent/api/v1/site"
    sites_response = requests.get(sites_url, headers=headers, verify=False, timeout=30)
    print(f"   Status: {sites_response.status_code}")
    
    if sites_response.status_code == 200:
        sites_data = sites_response.json()
        target_site_id = None
        for site in sites_data.get("response", []):
            if site.get("name") == site_name:
                target_site_id = site.get("id")
                print(f"   Site found: {site.get('name')} -> {site.get('id')}")
                print(f"   Site hierarchy: {site.get('siteHierarchy', 'N/A')}")
                break
        
        if not target_site_id:
            print(f"   ❌ Site '{site_name}' not found")
            return
    else:
        print(f"   ❌ Failed to get sites: {sites_response.text}")
        return
    
    # Try assignment
    print(f"\n4. Assigning device to site...")
    assign_url = f"https://{host}/dna/intent/api/v1/site/{target_site_id}/device"
    payload = {"device": [{"deviceId": device_id}]}
    
    print(f"   URL: {assign_url}")
    print(f"   Payload: {json.dumps(payload, indent=2)}")
    
    assign_response = requests.post(
        assign_url, 
        headers={**headers, "Content-Type": "application/json"}, 
        json=payload, 
        verify=False, 
        timeout=30
    )
    
    print(f"   Status: {assign_response.status_code}")
    print(f"   Response: {assign_response.text}")
    
    # Check if assignment worked
    print(f"\n5. Verifying assignment...")
    verify_response = requests.get(device_url, headers=headers, verify=False, timeout=20)
    if verify_response.status_code == 200:
        verify_data = verify_response.json()
        new_site_id = verify_data.get("response", {}).get("siteId")
        print(f"   New Site ID: {new_site_id}")
        if new_site_id == target_site_id:
            print("   ✅ Assignment successful!")
        else:
            print("   ⚠️  Assignment may be pending or failed")
    else:
        print(f"   ❌ Verification failed: {verify_response.text}")

if __name__ == "__main__":
    debug_device_assignment()
