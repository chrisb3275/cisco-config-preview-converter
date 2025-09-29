#!/usr/bin/env python3
"""
Discover Real Lab Devices
Connect to your actual DNAC and discover what devices are really in your lab
"""

import requests
import json
import yaml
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

def discover_network_devices():
    """Discover network devices from DNAC"""
    print("🔍 Discovering network devices from your real lab...")
    
    dnac_host = "10.122.126.239"
    token = get_dnac_token()
    
    if not token:
        return []
    
    # Get network devices
    devices_url = f"https://{dnac_host}/dna/intent/api/v1/network-device"
    headers = {'X-Auth-Token': token}
    
    try:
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
            print(f"❌ Failed to get devices: {response.status_code}")
            return []
    except Exception as e:
        print(f"❌ Error getting devices: {e}")
        return []

def discover_sites():
    """Discover sites from DNAC"""
    print("🏢 Discovering sites from your real lab...")
    
    dnac_host = "10.122.126.239"
    token = get_dnac_token()
    
    if not token:
        return []
    
    # Get sites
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
            return sites.get('response', [])
        else:
            print(f"❌ Failed to get sites: {response.status_code}")
            return []
    except Exception as e:
        print(f"❌ Error getting sites: {e}")
        return []

def format_device_info(device):
    """Format device information for display"""
    return {
        'name': device.get('hostname', 'Unknown'),
        'type': device.get('deviceType', 'Unknown'),
        'family': device.get('family', 'Unknown'),
        'ip': device.get('managementIpAddress', 'Unknown'),
        'status': device.get('reachabilityStatus', 'Unknown'),
        'software_version': device.get('softwareVersion', 'Unknown'),
        'serial': device.get('serialNumber', 'Unknown'),
        'mac': device.get('macAddress', 'Unknown'),
        'site': device.get('siteName', 'Unknown')
    }

def main():
    """Main function"""
    print("🚀 Discovering Real Lab Devices")
    print("=" * 60)
    
    # Discover devices
    devices = discover_network_devices()
    
    if not devices:
        print("❌ No devices found or error occurred")
        return
    
    print(f"\n📊 Found {len(devices)} devices in your real lab:")
    print("=" * 60)
    
    # Display devices
    for i, device in enumerate(devices, 1):
        info = format_device_info(device)
        print(f"\n{i}. {info['name']}")
        print(f"   Type: {info['type']}")
        print(f"   Family: {info['family']}")
        print(f"   IP: {info['ip']}")
        print(f"   Status: {info['status']}")
        print(f"   Software: {info['software_version']}")
        print(f"   Serial: {info['serial']}")
        print(f"   Site: {info['site']}")
    
    # Discover sites
    print("\n" + "=" * 60)
    sites = discover_sites()
    
    if sites:
        print(f"\n🏢 Found {len(sites)} sites in your real lab:")
        for i, site in enumerate(sites, 1):
            print(f"\n{i}. {site.get('name', 'Unknown')}")
            print(f"   Type: {site.get('siteType', 'Unknown')}")
            print(f"   Description: {site.get('description', 'No description')}")
    
    # Save discovered devices to file
    output_file = Path("discovered_lab_devices.json")
    with open(output_file, 'w') as f:
        json.dump({
            'devices': devices,
            'sites': sites,
            'discovery_time': str(Path().cwd())
        }, f, indent=2)
    
    print(f"\n💾 Device information saved to: {output_file}")
    print("\n🎉 Discovery complete!")

if __name__ == "__main__":
    main()
