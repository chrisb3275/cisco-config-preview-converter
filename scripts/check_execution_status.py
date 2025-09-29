#!/usr/bin/env python3
"""
Check the status of a DNAC execution
"""
import requests
import urllib3
import json
import time

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def get_token(host, username, password):
    url = f"https://{host}/dna/system/api/v1/auth/token"
    response = requests.post(url, auth=(username, password), verify=False, timeout=15)
    response.raise_for_status()
    return response.json().get("Token")

def check_execution_status():
    host = "10.122.127.124"
    username = "admin" 
    password = "CXlabs.123"
    execution_id = "20d77e97-d255-4bdd-a58f-1e2b0d0e421f"  # From the previous assignment
    
    print(f"🔍 Checking execution status for: {execution_id}")
    
    token = get_token(host, username, password)
    headers = {"X-Auth-Token": token}
    
    status_url = f"https://{host}/dna/platform/management/business-api/v1/execution-status/{execution_id}"
    
    for attempt in range(5):
        print(f"\n📋 Attempt {attempt + 1}/5:")
        response = requests.get(status_url, headers=headers, verify=False, timeout=20)
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Status: {json.dumps(data, indent=2)}")
            
            if data.get("status") in ["SUCCESS", "FAILURE"]:
                print(f"   🎯 Final status: {data.get('status')}")
                break
        else:
            print(f"   ❌ HTTP {response.status_code}: {response.text}")
        
        if attempt < 4:
            print("   ⏳ Waiting 10 seconds...")
            time.sleep(10)

if __name__ == "__main__":
    check_execution_status()
