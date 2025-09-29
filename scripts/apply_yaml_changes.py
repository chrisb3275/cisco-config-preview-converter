#!/usr/bin/env python3
"""
Apply YAML changes to real lab devices
This script reads your YAML file and applies changes to your actual lab
"""

import yaml
import requests
import json
import sys
from pathlib import Path

def get_dnac_token():
    """Get authentication token from DNAC"""
    dnac_host = "10.122.126.239"
    dnac_username = "admin"
    dnac_password = "CXlabs.123"
    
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

def load_device_inventory():
    """Load device inventory from YAML file"""
    try:
        with open('data/devices/device-inventory.yaml', 'r') as f:
            data = yaml.safe_load(f)
        return data.get('devices', [])
    except Exception as e:
        print(f"❌ Error loading YAML: {e}")
        return []

def get_site_id_by_name(site_name):
    """Get site ID by site name"""
    dnac_host = "10.122.126.239"
    token = get_dnac_token()
    
    if not token:
        return None
    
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
    dnac_host = "10.122.126.239"
    token = get_dnac_token()
    
    if not token:
        return None
    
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
    dnac_host = "10.122.126.239"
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
        
        if response.status_code == 200:
            print(f"✅ Successfully assigned device {device_ip} to site '{site_name}'")
            return True
        else:
            print(f"❌ Failed to assign device: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error assigning device: {e}")
        return False

def main():
    """Main function"""
    print("🔄 Applying YAML Changes to Real Lab")
    print("=" * 50)
    
    # Load device inventory from YAML
    devices = load_device_inventory()
    
    if not devices:
        print("❌ No devices found in YAML file")
        return
    
    print(f"📊 Found {len(devices)} devices in YAML file")
    
    # Process each device
    for device in devices:
        name = device.get('name', 'Unknown')
        site = device.get('site', 'Unknown')
        ip = device.get('management_ip', 'Unknown')
        
        print(f"\n🔧 Processing: {name}")
        print(f"   Site: {site}")
        print(f"   IP: {ip}")
        
        # Only process real lab devices (those with 10.x.x.x IPs)
        if ip.startswith('10.'):
            print(f"   📡 Applying to real lab...")
            success = assign_device_to_site(ip, site)
            if success:
                print(f"   ✅ Applied successfully!")
            else:
                print(f"   ❌ Failed to apply")
        else:
            print(f"   ⏭️  Skipping sample device (not in real lab)")

if __name__ == "__main__":
    main()
