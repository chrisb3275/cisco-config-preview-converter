#!/usr/bin/env python3
"""
Assign a device to a specific site in Catalyst Center (DNAC)
"""

import requests
import json
import sys
import os
import argparse
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def get_dnac_token():
    """Get authentication token from DNAC using env vars or defaults"""
    dnac_host = os.getenv("DNAC_HOST", "198.18.129.100")
    dnac_username = os.getenv("DNAC_USERNAME", "admin")
    dnac_password = os.getenv("DNAC_PASSWORD", "C1sco12345")
    
    auth_url = f"https://{dnac_host}/dna/system/api/v1/auth/token"
    
    try:
        response = requests.post(
            auth_url,
            auth=(dnac_username, dnac_password),
            verify=False,
            timeout=10
        )
        
        if response.status_code == 200:
            return response.json()['Token']
        else:
            print(f"❌ Authentication failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error getting token: {e}")
        return None

def get_site_id_by_name(site_name):
    """Get site ID by site name"""
    dnac_host = os.getenv("DNAC_HOST", "198.18.129.100")
    token = get_dnac_token()
    
    if not token:
        return None
    
    # Get all sites
    sites_url = f"https://{dnac_host}/dna/intent/api/v1/site"
    headers = {'X-Auth-Token': token}
    
    try:
        response = requests.get(
            sites_url,
            headers=headers,
            verify=False,
            timeout=10
        )
        
        if response.status_code == 200:
            sites = response.json()
            for site in sites.get('response', []):
                if site.get('name') == site_name:
                    return site.get('id')
            print(f"❌ Site '{site_name}' not found")
            return None
        else:
            print(f"❌ Failed to get sites: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error getting sites: {e}")
        return None

def get_device_id_by_ip(device_ip):
    """Get device ID by IP address"""
    dnac_host = os.getenv("DNAC_HOST", "198.18.129.100")
    token = get_dnac_token()
    
    if not token:
        return None
    
    # Get device by IP
    device_url = f"https://{dnac_host}/dna/intent/api/v1/network-device/ip-address/{device_ip}"
    headers = {'X-Auth-Token': token}
    
    try:
        response = requests.get(
            device_url,
            headers=headers,
            verify=False,
            timeout=10
        )
        
        if response.status_code == 200:
            device = response.json()
            return device.get('response', {}).get('id')
        else:
            print(f"❌ Failed to get device: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error getting device: {e}")
        return None

def assign_device_to_site(device_ip, site_name):
    """Assign a device to a specific site"""
    dnac_host = os.getenv("DNAC_HOST", "198.18.129.100")
    token = get_dnac_token()
    
    if not token:
        return False
    
    # Get device ID
    device_id = get_device_id_by_ip(device_ip)
    if not device_id:
        print(f"❌ Could not find device with IP {device_ip}")
        return False
    
    # Get site ID
    site_id = get_site_id_by_name(site_name)
    if not site_id:
        print(f"❌ Could not find site '{site_name}'")
        return False
    
    # Assign device to site
    assign_url = f"https://{dnac_host}/dna/intent/api/v1/site/{site_id}/device"
    headers = {
        'X-Auth-Token': token,
        'Content-Type': 'application/json'
    }
    
    payload = {
        "device": [
            {
                "deviceId": device_id
            }
        ]
    }
    
    try:
        response = requests.post(
            assign_url,
            headers=headers,
            json=payload,
            verify=False,
            timeout=10
        )
        
        if response.status_code in (200, 202):
            print(f"✅ Successfully assigned device {device_ip} to site '{site_name}'")
            return True
        else:
            print(f"❌ Failed to assign device: {response.status_code}")
            print(f"Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error assigning device: {e}")
        return False

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Assign a device to a site in Catalyst Center")
    parser.add_argument("--device-ip", required=True, help="Management IP of the device")
    parser.add_argument("--site-name", required=True, help="Target site name")
    args = parser.parse_args()

    print("🏢 Assign device to site (Catalyst Center)")
    print("=" * 50)
    print(f"📡 Device IP: {args.device_ip}")
    print(f"🏢 Target Site: {args.site_name}")

    success = assign_device_to_site(args.device_ip, args.site_name)

    if success:
        print(f"\n🎉 Device successfully assigned to {args.site_name} site!")
    else:
        print(f"\n❌ Failed to assign device to {args.site_name} site")

if __name__ == "__main__":
    main()
