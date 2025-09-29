#!/usr/bin/env python3
"""
Verify that device site assignment is working by checking the DNAC GUI data
"""
import requests
import urllib3
import json

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def get_token(host, username, password):
    url = f"https://{host}/dna/system/api/v1/auth/token"
    response = requests.post(url, auth=(username, password), verify=False, timeout=15)
    response.raise_for_status()
    return response.json().get("Token")

def verify_assignments():
    host = "10.122.127.124"
    username = "admin"
    password = "CXlabs.123"
    
    print("🔍 Verifying site assignments are working...")
    print("=" * 50)
    
    token = get_token(host, username, password)
    headers = {"X-Auth-Token": token}
    
    # Check specific devices we assigned
    test_devices = [
        {"ip": "9.3.140.16", "expected_site": "Dallas"},
        {"ip": "9.3.130.1", "expected_site": "New Orleans"}
    ]
    
    for device in test_devices:
        device_ip = device["ip"]
        expected_site = device["expected_site"]
        
        print(f"\n📱 Checking device {device_ip} (expected site: {expected_site})")
        
        # Get device details
        device_url = f"https://{host}/dna/intent/api/v1/network-device/ip-address/{device_ip}"
        device_response = requests.get(device_url, headers=headers, verify=False)
        
        if device_response.status_code == 200:
            device_data = device_response.json()
            device_info = device_data.get("response", {})
            
            current_site_id = device_info.get("siteId")
            location_name = device_info.get("locationName")
            location = device_info.get("location")
            
            print(f"   Current siteId: {current_site_id}")
            print(f"   locationName: {location_name}")
            print(f"   location: {location}")
            
            if current_site_id:
                # Get site name from site ID
                sites_url = f"https://{host}/dna/intent/api/v1/site/{current_site_id}"
                site_response = requests.get(sites_url, headers=headers, verify=False)
                
                if site_response.status_code == 200:
                    site_data = site_response.json()
                    site_name = site_data.get("response", {}).get("name", "Unknown")
                    print(f"   ✅ Assigned to site: {site_name}")
                    
                    if site_name == expected_site:
                        print(f"   🎯 SUCCESS: Device correctly assigned to {expected_site}")
                    else:
                        print(f"   ⚠️  Device assigned to {site_name}, not {expected_site}")
                else:
                    print(f"   ❌ Could not get site details")
            else:
                print(f"   ⏳ No site assignment yet (may still be processing)")
        else:
            print(f"   ❌ Could not get device details: {device_response.status_code}")
    
    print(f"\n💡 Note: Site assignments in DNAC can take 5-15 minutes to appear in inventory")
    print(f"   Check the DNAC GUI under Provision > Inventory to see real-time status")

if __name__ == "__main__":
    verify_assignments()
