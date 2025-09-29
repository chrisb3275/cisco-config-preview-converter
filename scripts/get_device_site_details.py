#!/usr/bin/env python3
"""
Get detailed site information for specific devices
"""

import requests
import json
import sys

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

def get_device_site_details(device_ip):
    """Get detailed site information for a specific device"""
    dnac_host = "10.122.126.239"
    token = get_dnac_token()
    
    if not token:
        return None
    
    # Get device details by IP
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
            return response.json()
        else:
            print(f"❌ Failed to get device details: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error getting device details: {e}")
        return None

def get_site_hierarchy():
    """Get site hierarchy information"""
    dnac_host = "10.122.126.239"
    token = get_dnac_token()
    
    if not token:
        return None
    
    # Get site hierarchy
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
            return response.json()
        else:
            print(f"❌ Failed to get sites: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error getting sites: {e}")
        return None

def main():
    """Main function"""
    print("🔍 Getting Catalyst 9300 Site Details")
    print("=" * 50)
    
    # Get details for the Catalyst 9300 switch
    device_ip = "10.2.130.5"  # CNXS-9300-1.attpsl.cisco.com
    print(f"📡 Querying device: {device_ip}")
    
    device_details = get_device_site_details(device_ip)
    
    if device_details:
        device = device_details.get('response', {})
        print(f"\n📊 Device Details:")
        print(f"  Name: {device.get('hostname', 'Unknown')}")
        print(f"  IP: {device.get('managementIpAddress', 'Unknown')}")
        print(f"  Type: {device.get('deviceType', 'Unknown')}")
        print(f"  Family: {device.get('family', 'Unknown')}")
        print(f"  Status: {device.get('reachabilityStatus', 'Unknown')}")
        print(f"  Site ID: {device.get('siteId', 'Unknown')}")
        print(f"  Site Name: {device.get('siteName', 'Unknown')}")
        print(f"  Location: {device.get('location', 'Unknown')}")
        print(f"  Serial: {device.get('serialNumber', 'Unknown')}")
        print(f"  Software: {device.get('softwareVersion', 'Unknown')}")
        
        # Get site hierarchy to understand the site structure
        print(f"\n🏢 Site Hierarchy Information:")
        sites_data = get_site_hierarchy()
        
        if sites_data:
            sites = sites_data.get('response', [])
            # Find the specific site for this device
            site_id = device.get('siteId')
            if site_id:
                for site in sites:
                    if site.get('id') == site_id:
                        print(f"  Site Name: {site.get('name', 'Unknown')}")
                        print(f"  Site Type: {site.get('siteType', 'Unknown')}")
                        print(f"  Site Description: {site.get('description', 'No description')}")
                        print(f"  Site Hierarchy: {site.get('siteHierarchy', 'Unknown')}")
                        break
                else:
                    print(f"  Site ID {site_id} not found in site hierarchy")
            else:
                print("  No site ID found for this device")
    else:
        print("❌ Could not retrieve device details")

if __name__ == "__main__":
    main()
