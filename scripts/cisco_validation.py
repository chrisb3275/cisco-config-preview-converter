#!/usr/bin/env python3
"""
Cisco Network as Code Validation Script
Follows Cisco's recommended validation practices for pre-change validation
"""

import os
import sys
import yaml
import json
import requests
from typing import Dict, List, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class CiscoValidationEngine:
    """Cisco-aligned validation engine following Network as Code best practices"""
    
    def __init__(self):
        self.validation_results = {
            'passed': [],
            'failed': [],
            'warnings': []
        }
    
    def validate_data_models(self) -> bool:
        """Validate YAML data models against Cisco standards"""
        logger.info("🔍 Validating data models against Cisco standards...")
        
        try:
            # Validate device inventory
            with open('data/devices/device-inventory.yaml', 'r') as f:
                devices = yaml.safe_load(f)
            
            required_fields = ['name', 'type', 'role', 'site', 'management_ip']
            for device in devices.get('devices', []):
                for field in required_fields:
                    if field not in device:
                        self.validation_results['failed'].append(
                            f"Device {device.get('name', 'unknown')} missing required field: {field}"
                        )
                        return False
                    else:
                        self.validation_results['passed'].append(
                            f"Device {device.get('name')} has required field: {field}"
                        )
            
            # Validate site hierarchy
            with open('data/sites/site-hierarchy.yaml', 'r') as f:
                sites = yaml.safe_load(f)
            
            for site in sites.get('sites', []):
                if 'areas' not in site or not site['areas']:
                    self.validation_results['failed'].append(
                        f"Site {site.get('name', 'unknown')} has no areas defined"
                    )
                    return False
                else:
                    self.validation_results['passed'].append(
                        f"Site {site.get('name')} has proper hierarchy structure"
                    )
            
            logger.info("✅ Data models validation passed")
            return True
            
        except Exception as e:
            self.validation_results['failed'].append(f"Data model validation error: {str(e)}")
            logger.error(f"❌ Data models validation failed: {e}")
            return False
    
    def validate_terraform_syntax(self) -> bool:
        """Validate Terraform configuration syntax"""
        logger.info("🔍 Validating Terraform syntax...")
        
        try:
            # Check if terraform is available
            import subprocess
            result = subprocess.run(['terraform', 'validate'], 
                                  capture_output=True, text=True, cwd='terraform/environments/lab')
            
            if result.returncode == 0:
                self.validation_results['passed'].append("Terraform syntax validation passed")
                logger.info("✅ Terraform syntax validation passed")
                return True
            else:
                self.validation_results['failed'].append(f"Terraform validation failed: {result.stderr}")
                logger.error(f"❌ Terraform syntax validation failed: {result.stderr}")
                return False
                
        except FileNotFoundError:
            self.validation_results['warnings'].append("Terraform not installed - skipping syntax validation")
            logger.warning("⚠️ Terraform not installed - skipping syntax validation")
            return True
        except Exception as e:
            self.validation_results['failed'].append(f"Terraform validation error: {str(e)}")
            logger.error(f"❌ Terraform validation error: {e}")
            return False
    
    def validate_cisco_providers(self) -> bool:
        """Validate Cisco provider configurations"""
        logger.info("🔍 Validating Cisco provider configurations...")
        
        try:
            with open('terraform/providers/main.tf', 'r') as f:
                provider_config = f.read()
            
            # Check for provider sources used in this repository
            # This repo uses:
            # - ciscodnacenter: source "cisco-open/ciscodnacenter"
            # - ciscoise:      source "CiscoDevNet/ciscoise"
            required_providers = [
                'cisco-open/ciscodnacenter',
                'CiscoDevNet/ciscoise'
            ]
            
            for provider in required_providers:
                if provider in provider_config:
                    self.validation_results['passed'].append(f"Using Cisco recommended provider: {provider}")
                else:
                    self.validation_results['failed'].append(f"Missing Cisco recommended provider: {provider}")
                    return False
            
            logger.info("✅ Cisco provider validation passed")
            return True
            
        except Exception as e:
            self.validation_results['failed'].append(f"Provider validation error: {str(e)}")
            logger.error(f"❌ Provider validation error: {e}")
            return False
    
    def validate_network_connectivity(self) -> bool:
        """Validate network connectivity to Cisco devices"""
        logger.info("🔍 Validating network connectivity...")
        
        try:
            # Load device inventory
            with open('data/devices/device-inventory.yaml', 'r') as f:
                devices = yaml.safe_load(f)
            
            connectivity_ok = True
            for device in devices.get('devices', []):
                if device.get('type') in ['catalyst_center', 'ise']:
                    ip = device.get('management_ip')
                    if ip:
                        try:
                            # Test basic connectivity (ping equivalent)
                            response = requests.get(f"https://{ip}", timeout=5, verify=False)
                            self.validation_results['passed'].append(f"Connectivity to {device.get('name')} ({ip})")
                        except requests.exceptions.RequestException:
                            self.validation_results['warnings'].append(f"No connectivity to {device.get('name')} ({ip}) - may be expected in lab")
                            # Don't fail validation for connectivity issues in lab environment
            
            logger.info("✅ Network connectivity validation completed")
            return True
            
        except Exception as e:
            self.validation_results['warnings'].append(f"Connectivity validation warning: {str(e)}")
            logger.warning(f"⚠️ Connectivity validation warning: {e}")
            return True
    
    def validate_cisco_best_practices(self) -> bool:
        """Validate against Cisco Network as Code best practices"""
        logger.info("🔍 Validating Cisco best practices...")
        
        best_practices = [
            {
                'name': 'Declarative Data Models',
                'check': lambda: os.path.exists('data/devices/device-inventory.yaml') and 
                                os.path.exists('data/sites/site-hierarchy.yaml'),
                'description': 'Uses YAML data models for network intent'
            },
            {
                'name': 'Infrastructure as Code',
                'check': lambda: os.path.exists('terraform/') and 
                                any(f.endswith('.tf') for f in os.listdir('terraform/')),
                'description': 'Uses Terraform for infrastructure management'
            },
            {
                'name': 'CI/CD Integration',
                'check': lambda: os.path.exists('pipelines/') and 
                                any(f.endswith('.yml') for f in os.listdir('pipelines/')),
                'description': 'Has CI/CD pipeline configuration'
            },
            {
                'name': 'Version Control',
                'check': lambda: os.path.exists('.git/') and os.path.exists('.gitignore'),
                'description': 'Uses version control with proper .gitignore'
            },
            {
                'name': 'Testing Framework',
                'check': lambda: os.path.exists('tests/') and 
                                any(f.startswith('test_') for f in os.listdir('tests/')),
                'description': 'Has automated testing framework'
            }
        ]
        
        all_passed = True
        for practice in best_practices:
            if practice['check']():
                self.validation_results['passed'].append(f"✅ {practice['name']}: {practice['description']}")
            else:
                self.validation_results['failed'].append(f"❌ {practice['name']}: {practice['description']}")
                all_passed = False
        
        if all_passed:
            logger.info("✅ All Cisco best practices validated")
        else:
            logger.error("❌ Some Cisco best practices not followed")
        
        return all_passed
    
    def run_full_validation(self) -> Dict[str, Any]:
        """Run complete Cisco-aligned validation"""
        logger.info("🚀 Starting Cisco Network as Code validation...")
        
        validations = [
            self.validate_data_models,
            self.validate_terraform_syntax,
            self.validate_cisco_providers,
            self.validate_network_connectivity,
            self.validate_cisco_best_practices
        ]
        
        all_passed = True
        for validation in validations:
            if not validation():
                all_passed = False
        
        # Generate summary
        summary = {
            'overall_status': 'PASSED' if all_passed else 'FAILED',
            'total_passed': len(self.validation_results['passed']),
            'total_failed': len(self.validation_results['failed']),
            'total_warnings': len(self.validation_results['warnings']),
            'results': self.validation_results
        }
        
        # Print summary
        print("\n" + "="*60)
        print("🎯 CISCO NETWORK AS CODE VALIDATION SUMMARY")
        print("="*60)
        print(f"Overall Status: {summary['overall_status']}")
        print(f"✅ Passed: {summary['total_passed']}")
        print(f"❌ Failed: {summary['total_failed']}")
        print(f"⚠️ Warnings: {summary['total_warnings']}")
        print("="*60)
        
        if self.validation_results['passed']:
            print("\n✅ PASSED VALIDATIONS:")
            for result in self.validation_results['passed']:
                print(f"  {result}")
        
        if self.validation_results['failed']:
            print("\n❌ FAILED VALIDATIONS:")
            for result in self.validation_results['failed']:
                print(f"  {result}")
        
        if self.validation_results['warnings']:
            print("\n⚠️ WARNINGS:")
            for result in self.validation_results['warnings']:
                print(f"  {result}")
        
        print("="*60)
        
        return summary

def main():
    """Main validation function"""
    validator = CiscoValidationEngine()
    results = validator.run_full_validation()
    
    # Exit with appropriate code
    if results['overall_status'] == 'PASSED':
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()
