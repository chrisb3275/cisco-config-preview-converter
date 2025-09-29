#!/usr/bin/env python3
"""
Explore DNAC APIs to find the correct device site assignment method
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

def explore_apis():
    host = "10.122.127.124"
    username = "admin"
    password = "CXlabs.123"
    device_ip = "9.3.140.16"
    
    print(f"🔍 Exploring DNAC APIs for device site assignment")
    print("=" * 60)
    
    token = get_token(host, username, password)
    headers = {"X-Auth-Token": token}
    
    # Get device details first
    device_url = f"https://{host}/dna/intent/api/v1/network-device/ip-address/{device_ip}"
    device_response = requests.get(device_url, headers=headers, verify=False)
    device_data = device_response.json()
    device_id = device_data.get("response", {}).get("id")
    
    print(f"Device ID: {device_id}")
    print(f"Current location: {device_data.get('response', {}).get('location')}")
    print(f"Current locationName: {device_data.get('response', {}).get('locationName')}")
    
    # Try 1: Check what APIs are available for network-device
    print(f"\n🔍 Testing different device update approaches:")
    
    # Method 1: PUT to update device location directly
    print(f"\n1️⃣ Trying PUT /network-device (update location field)")
    update_payload = {
        "location": "Dallas",
        "locationName": "Dallas", 
        "id": device_id
    }
    
    update_url = f"https://{host}/dna/intent/api/v1/network-device"
    update_response = requests.put(update_url, headers={**headers, "Content-Type": "application/json"}, 
                                   json=update_payload, verify=False)
    print(f"   Status: {update_response.status_code}")
    print(f"   Response: {update_response.text}")
    
    if update_response.status_code not in [200, 202]:
        # Method 2: Try site membership API
        print(f"\n2️⃣ Trying site membership API")
        site_name = "Dallas"
        
        # Get Dallas site ID
        sites_url = f"https://{host}/dna/intent/api/v1/site"
        sites_response = requests.get(sites_url, headers=headers, verify=False)
        sites_data = sites_response.json()
        
        dallas_site_id = None
        for site in sites_data.get("response", []):
            if site.get("name") == site_name:
                dallas_site_id = site.get("id")
                break
        
        if dallas_site_id:
            membership_payload = {
                "deviceId": [device_id]
            }
            
            membership_url = f"https://{host}/dna/intent/api/v1/site/{dallas_site_id}/assignDevices"
            membership_response = requests.post(membership_url, 
                                               headers={**headers, "Content-Type": "application/json"},
                                               json=membership_payload, verify=False)
            print(f"   Status: {membership_response.status_code}")
            print(f"   Response: {membership_response.text}")
            
            if membership_response.status_code not in [200, 202]:
                # Method 3: Try different site assignment endpoint
                print(f"\n3️⃣ Trying alternative site assignment")
                alt_payload = {
                    "deviceIds": [device_id]
                }
                
                alt_url = f"https://{host}/dna/intent/api/v1/site/{dallas_site_id}/device"
                alt_response = requests.post(alt_url,
                                           headers={**headers, "Content-Type": "application/json"},
                                           json=alt_payload, verify=False)
                print(f"   Status: {alt_response.status_code}")
                print(f"   Response: {alt_response.text}")
                
                if alt_response.status_code not in [200, 202]:
                    # Method 4: Try PATCH method
                    print(f"\n4️⃣ Trying PATCH method for device update")
                    patch_payload = {
                        "location": site_name,
                        "locationName": site_name
                    }
                    
                    patch_url = f"https://{host}/dna/intent/api/v1/network-device/{device_id}"
                    patch_response = requests.patch(patch_url,
                                                  headers={**headers, "Content-Type": "application/json"},
                                                  json=patch_payload, verify=False)
                    print(f"   Status: {patch_response.status_code}")
                    print(f"   Response: {patch_response.text}")

if __name__ == "__main__":
    explore_apis()
