#!/usr/bin/env python3
"""
Fixed site assignment - try different API approaches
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

def try_device_assignment():
    host = "10.122.127.124"
    username = "admin"
    password = "CXlabs.123"
    device_ip = "9.3.140.16"
    site_name = "Dallas"
    
    print(f"🔧 Trying fixed assignment of {device_ip} to {site_name}")
    print("=" * 60)
    
    token = get_token(host, username, password)
    headers = {"X-Auth-Token": token, "Content-Type": "application/json"}
    
    # Get device
    device_url = f"https://{host}/dna/intent/api/v1/network-device/ip-address/{device_ip}"
    device_response = requests.get(device_url, headers={"X-Auth-Token": token}, verify=False)
    device_data = device_response.json()
    device_id = device_data.get("response", {}).get("id")
    device_type = device_data.get("response", {}).get("type", "")
    
    print(f"Device ID: {device_id}")
    print(f"Device Type: {device_type}")
    
    # Get site
    sites_url = f"https://{host}/dna/intent/api/v1/site"
    sites_response = requests.get(sites_url, headers={"X-Auth-Token": token}, verify=False)
    sites_data = sites_response.json()
    
    site_id = None
    for site in sites_data.get("response", []):
        if site.get("name") == site_name:
            site_id = site.get("id")
            break
    
    print(f"Site ID: {site_id}")
    
    # Try approach 1: Include type in payload
    print("\n🔄 Approach 1: Including device type")
    payload1 = {
        "device": [
            {
                "deviceId": device_id,
                "type": device_type
            }
        ]
    }
    
    assign_url = f"https://{host}/dna/intent/api/v1/site/{site_id}/device"
    response1 = requests.post(assign_url, headers=headers, json=payload1, verify=False)
    print(f"Status: {response1.status_code}")
    print(f"Response: {response1.text}")
    
    if response1.status_code not in [200, 202]:
        # Try approach 2: Different API endpoint - assign membership
        print("\n🔄 Approach 2: Using site membership API")
        membership_url = f"https://{host}/dna/intent/api/v1/membership/{site_id}"
        payload2 = {
            "device": [
                {
                    "serialNumber": device_data.get("response", {}).get("serialNumber"),
                    "deviceId": device_id
                }
            ]
        }
        
        response2 = requests.post(membership_url, headers=headers, json=payload2, verify=False)
        print(f"Status: {response2.status_code}") 
        print(f"Response: {response2.text}")
        
        if response2.status_code not in [200, 202]:
            # Try approach 3: Update device location directly
            print("\n🔄 Approach 3: Using device update API")
            update_url = f"https://{host}/dna/intent/api/v1/network-device"
            payload3 = {
                "id": device_id,
                "location": site_name,
                "locationName": site_name
            }
            
            response3 = requests.put(update_url, headers=headers, json=payload3, verify=False)
            print(f"Status: {response3.status_code}")
            print(f"Response: {response3.text}")

if __name__ == "__main__":
    try_device_assignment()
