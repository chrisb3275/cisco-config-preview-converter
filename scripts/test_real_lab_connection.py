#!/usr/bin/env python3
"""
Test Real Lab Connection
Connect to your actual DNAC and ISE lab environment
"""

import requests
import json
import yaml
import sys
from pathlib import Path

def test_dnac_connection():
    """Test connection to your real DNAC"""
    print("🔍 Testing DNAC Connection...")
    
    dnac_host = "10.122.126.239"
    dnac_username = "admin"
    dnac_password = "CXlabs.123"
    
    # DNAC API endpoints
    auth_url = f"https://{dnac_host}/dna/system/api/v1/auth/token"
    status_url = f"https://{dnac_host}/dna/intent/api/v1/network-device"
    
    try:
        # Get authentication token
        print(f"  📡 Connecting to DNAC at {dnac_host}...")
        auth_response = requests.post(
            auth_url,
            auth=(dnac_username, dnac_password),
            verify=False,
            timeout=10
        )
        
        if auth_response.status_code == 200:
            token = auth_response.json()['Token']
            print("  ✅ DNAC Authentication successful!")
            
            # Test API access
            headers = {'X-Auth-Token': token}
            api_response = requests.get(
                status_url,
                headers=headers,
                verify=False,
                timeout=10
            )
            
            if api_response.status_code == 200:
                devices = api_response.json()
                print(f"  ✅ DNAC API access successful!")
                print(f"  📊 Found {len(devices.get('response', []))} network devices")
                return True
            else:
                print(f"  ❌ DNAC API access failed: {api_response.status_code}")
                return False
        else:
            print(f"  ❌ DNAC Authentication failed: {auth_response.status_code}")
            return False
            
    except requests.exceptions.ConnectTimeout:
        print(f"  ❌ Connection timeout to {dnac_host}")
        return False
    except requests.exceptions.ConnectionError:
        print(f"  ❌ Connection error to {dnac_host}")
        return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False

def test_ise_connection():
    """Test connection to your real ISE"""
    print("\n🔍 Testing ISE Connection...")
    
    ise_host = "10.122.127.130"
    ise_username = "admin"
    ise_password = "CXlabs.123"
    
    # ISE API endpoints
    auth_url = f"https://{ise_host}/ers/config/op/systeminfo"
    
    try:
        print(f"  📡 Connecting to ISE at {ise_host}...")
        response = requests.get(
            auth_url,
            auth=(ise_username, ise_password),
            verify=False,
            timeout=10
        )
        
        if response.status_code == 200:
            print("  ✅ ISE connection successful!")
            return True
        else:
            print(f"  ❌ ISE connection failed: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectTimeout:
        print(f"  ❌ Connection timeout to {ise_host}")
        return False
    except requests.exceptions.ConnectionError:
        print(f"  ❌ Connection error to {ise_host}")
        return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False

def main():
    """Main function"""
    print("🚀 Testing Real Lab Connection")
    print("=" * 50)
    
    # Test DNAC
    dnac_success = test_dnac_connection()
    
    # Test ISE
    ise_success = test_ise_connection()
    
    print("\n" + "=" * 50)
    print("📊 CONNECTION TEST RESULTS:")
    print(f"  DNAC (10.122.126.239): {'✅ SUCCESS' if dnac_success else '❌ FAILED'}")
    print(f"  ISE (10.122.127.130): {'✅ SUCCESS' if ise_success else '❌ FAILED'}")
    
    if dnac_success and ise_success:
        print("\n🎉 All connections successful! Your lab is ready for Network as Code!")
        return True
    else:
        print("\n⚠️  Some connections failed. Check your lab configuration.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
