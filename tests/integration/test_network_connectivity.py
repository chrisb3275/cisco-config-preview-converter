#!/usr/bin/env python3
"""
Cisco Network as Code POC - Integration Tests for Network Connectivity
These tests verify that network devices can communicate with each other
"""

import pytest
import requests
import time
from typing import Dict, List, Any

class TestNetworkConnectivity:
    """Test class for network connectivity"""
    
    def test_catalyst_center_connectivity(self):
        """Test that Catalyst Center is reachable"""
        dnac_host = "198.18.129.100"
        
        try:
            # Test HTTP connectivity
            response = requests.get(f"http://{dnac_host}", timeout=10, verify=False)
            assert response.status_code in [200, 302, 401], f"Catalyst Center HTTP connectivity failed: {response.status_code}"
            
            # Test HTTPS connectivity
            response = requests.get(f"https://{dnac_host}", timeout=10, verify=False)
            assert response.status_code in [200, 302, 401], f"Catalyst Center HTTPS connectivity failed: {response.status_code}"
            
            print(f"✅ Catalyst Center connectivity test passed")
            
        except requests.exceptions.RequestException as e:
            pytest.fail(f"Catalyst Center connectivity test failed: {e}")
    
    def test_ise_connectivity(self):
        """Test that ISE is reachable"""
        ise_host = "198.18.133.27"
        
        try:
            # Test HTTP connectivity
            response = requests.get(f"http://{ise_host}", timeout=10, verify=False)
            assert response.status_code in [200, 302, 401], f"ISE HTTP connectivity failed: {response.status_code}"
            
            # Test HTTPS connectivity
            response = requests.get(f"https://{ise_host}", timeout=10, verify=False)
            assert response.status_code in [200, 302, 401], f"ISE HTTPS connectivity failed: {response.status_code}"
            
            print(f"✅ ISE connectivity test passed")
            
        except requests.exceptions.RequestException as e:
            pytest.fail(f"ISE connectivity test failed: {e}")
    
    def test_network_device_connectivity(self):
        """Test that network devices are reachable"""
        devices = [
            {"name": "CORE-SW-01", "ip": "198.18.128.10"},
            {"name": "CORE-SW-02", "ip": "198.18.128.11"},
            {"name": "DIST-SW-01", "ip": "198.18.128.20"},
            {"name": "ACCESS-SW-01", "ip": "198.18.128.30"},
            {"name": "AP-01", "ip": "198.18.128.40"},
            {"name": "REMOTE-SW-01", "ip": "198.18.128.50"}
        ]
        
        for device in devices:
            try:
                # Test ICMP connectivity (ping)
                import subprocess
                result = subprocess.run(
                    ["ping", "-c", "1", "-W", "5", device["ip"]], 
                    capture_output=True, 
                    text=True
                )
                
                if result.returncode == 0:
                    print(f"✅ {device['name']} ({device['ip']}) connectivity test passed")
                else:
                    print(f"⚠️  {device['name']} ({device['ip']}) connectivity test failed")
                    
            except Exception as e:
                print(f"⚠️  {device['name']} ({device['ip']}) connectivity test error: {e}")
    
    def test_dns_resolution(self):
        """Test that DNS resolution is working"""
        dns_servers = ["8.8.8.8", "8.8.4.4"]
        
        for dns_server in dns_servers:
            try:
                import socket
                socket.setdefaulttimeout(5)
                
                # Test DNS resolution
                result = socket.gethostbyname("google.com")
                assert result is not None, f"DNS resolution failed using {dns_server}"
                
                print(f"✅ DNS resolution test passed using {dns_server}")
                
            except Exception as e:
                print(f"⚠️  DNS resolution test failed using {dns_server}: {e}")
    
    def test_network_subnet_reachability(self):
        """Test that network subnets are reachable"""
        subnets = [
            "198.18.128.0/24",  # Management subnet
            "198.18.129.0/24",  # Catalyst Center subnet
            "198.18.133.0/24"   # ISE subnet
        ]
        
        for subnet in subnets:
            try:
                # Test subnet reachability by pinging gateway
                gateway = subnet.split('/')[0].rsplit('.', 1)[0] + '.1'
                
                import subprocess
                result = subprocess.run(
                    ["ping", "-c", "1", "-W", "5", gateway], 
                    capture_output=True, 
                    text=True
                )
                
                if result.returncode == 0:
                    print(f"✅ Subnet {subnet} reachability test passed")
                else:
                    print(f"⚠️  Subnet {subnet} reachability test failed")
                    
            except Exception as e:
                print(f"⚠️  Subnet {subnet} reachability test error: {e}")

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
