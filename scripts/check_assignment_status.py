#!/usr/bin/env python3
"""
Check the status of device assignment and verify current site assignment
"""

import requests
import json
import time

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

def check_device_site_assignment(device_ip):
    """Check current site assignment for a device"""
    dnac_host = "10.122.126.239"
    token = get_dnac_token()
    
    if not token:
        return None
    
    # Get device details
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
            device = response.json().get('response', {})
            return {
                'hostname': device.get('hostname', 'Unknown'),
                'ip': device.get('managementIpAddress', 'Unknown'),
                'site_id': device.get('siteId', 'Unknown'),
                'site_name': device.get('siteName', 'Unknown'),
                'status': device.get('reachabilityStatus', 'Unknown')
            }
        else:
            print(f"❌ Failed to get device: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error getting device: {e}")
        return None

def get_site_devices(site_name):
    """Get all devices assigned to a specific site"""
    dnac_host = "10.122.126.239"
    token = get_dnac_token()
    
    if not token:
        return []
    
    # Get site ID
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
            site_id = None
            for site in sites.get('response', []):
                if site.get('name') == site_name:
                    site_id = site.get('id')
                    break
            
            if not site_id:
                print(f"❌ Site '{site_name}' not found")
                return []
            
            # Get devices in site
            devices_url = f"https://{dnac_host}/dna/intent/api/v1/site/{site_id}/device"
            response = requests.get(
                devices_url,
                headers=headers,
                verify=False,
                timeout=10
            )
            
            if response.status_code == 200:
                devices = response.json()
                return devices.get('response', [])
            else:
                print(f"❌ Failed to get site devices: {response.status_code}")
                return []
        else:
            print(f"❌ Failed to get sites: {response.status_code}")
            return []
    except Exception as e:
        print(f"❌ Error getting site devices: {e}")
        return []

def main():
    """Main function"""
    print("🔍 Checking Device Assignment Status")
    print("=" * 50)
    
    device_ip = "10.2.130.5"  # CNXS-9300-1.attpsl.cisco.com
    site_name = "Tampa"
    
    print(f"📡 Checking device: {device_ip}")
    print(f"🏢 Target site: {site_name}")
    
    # Check current device assignment
    device_info = check_device_site_assignment(device_ip)
    
    if device_info:
        print(f"\n📊 Current Device Status:")
        print(f"  Name: {device_info['hostname']}")
        print(f"  IP: {device_info['ip']}")
        print(f"  Site ID: {device_info['site_id']}")
        print(f"  Site Name: {device_info['site_name']}")
        print(f"  Status: {device_info['status']}")
        
        if device_info['site_name'] == site_name:
            print(f"\n✅ SUCCESS! Device is now assigned to {site_name} site!")
        elif device_info['site_name'] != 'Unknown':
            print(f"\n⚠️  Device is assigned to different site: {device_info['site_name']}")
        else:
            print(f"\n⏳ Device assignment may still be processing...")
    else:
        print("❌ Could not retrieve device information")
    
    # Check all devices in Tampa site
    print(f"\n🏢 Devices currently in {site_name} site:")
    tampa_devices = get_site_devices(site_name)
    
    if tampa_devices:
        print(f"  Found {len(tampa_devices)} devices:")
        for i, device in enumerate(tampa_devices, 1):
            print(f"  {i}. {device.get('hostname', 'Unknown')} ({device.get('managementIpAddress', 'Unknown')})")
    else:
        print(f"  No devices found in {site_name} site")

if __name__ == "__main__":
    main()
