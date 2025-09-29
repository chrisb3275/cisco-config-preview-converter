#!/usr/bin/env python3
"""
Cisco Network as Code POC - Pre-Deployment Validation Script
Based on Cisco best practices and Network as Code methodology
"""

import yaml
import json
import requests
import sys
import os
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PreDeploymentValidator:
    def __init__(self, project_root=None):
        self.project_root = project_root or Path(__file__).parent.parent
        self.data_dir = self.project_root / 'data'
        self.templates_dir = self.project_root / 'templates'
        self.terraform_dir = self.project_root / 'terraform'
        self.validation_results = {
            'passed': [],
            'failed': [],
            'warnings': []
        }
    
    def validate_all(self):
        """Run all pre-deployment validations"""
        logger.info("🔍 Starting pre-deployment validation...")
        
        # Data model validation
        self.validate_data_models()
        
        # Template validation
        self.validate_templates()
        
        # Terraform validation
        self.validate_terraform()
        
        # Cisco-specific validation
        self.validate_cisco_requirements()
        
        # Generate validation report
        self.generate_validation_report()
        
        # Return overall result
        return len(self.validation_results['failed']) == 0
    
    def validate_data_models(self):
        """Validate YAML data models"""
        logger.info("📊 Validating data models...")
        
        required_data_files = [
            'devices/device-inventory.yaml',
            'sites/site-hierarchy.yaml',
            'network_profiles.nac.yaml',
            'network_settings.nac.yaml',
            'fabric.nac.yaml',
            'templates.nac.yaml'
        ]
        
        for file_path in required_data_files:
            full_path = self.data_dir / file_path
            if full_path.exists():
                try:
                    with open(full_path, 'r') as f:
                        data = yaml.safe_load(f)
                    
                    # Basic structure validation
                    if self.validate_yaml_structure(data, file_path):
                        self.validation_results['passed'].append(f"Data model {file_path} structure is valid")
                    else:
                        self.validation_results['failed'].append(f"Data model {file_path} structure is invalid")
                        
                except yaml.YAMLError as e:
                    self.validation_results['failed'].append(f"YAML syntax error in {file_path}: {e}")
                except Exception as e:
                    self.validation_results['failed'].append(f"Error validating {file_path}: {e}")
            else:
                self.validation_results['warnings'].append(f"Data model {file_path} not found")
    
    def validate_yaml_structure(self, data, file_path):
        """Validate YAML structure based on file type"""
        if 'device-inventory.yaml' in file_path:
            return 'devices' in data and isinstance(data['devices'], list)
        elif 'site-hierarchy.yaml' in file_path:
            return 'sites' in data and isinstance(data['sites'], list)
        elif 'network_profiles.nac.yaml' in file_path:
            return 'catalyst_center' in data and 'network_profiles' in data['catalyst_center']
        elif 'network_settings.nac.yaml' in file_path:
            return 'catalyst_center' in data and 'network_settings' in data['catalyst_center']
        elif 'fabric.nac.yaml' in file_path:
            return 'catalyst_center' in data and 'fabric' in data['catalyst_center']
        elif 'templates.nac.yaml' in file_path:
            return 'catalyst_center' in data and 'templates' in data['catalyst_center']
        
        return True  # Default to valid if structure is unknown
    
    def validate_templates(self):
        """Validate Jinja2 templates"""
        logger.info("📝 Validating templates...")
        
        template_dirs = ['ios-xe', 'aci', 'catalyst-center']
        
        for template_dir in template_dirs:
            template_path = self.templates_dir / template_dir
            if template_path.exists():
                template_files = list(template_path.glob('*.j2'))
                if template_files:
                    self.validation_results['passed'].append(f"Found {len(template_files)} templates in {template_dir}")
                else:
                    self.validation_results['warnings'].append(f"No .j2 templates found in {template_dir}")
            else:
                self.validation_results['warnings'].append(f"Template directory {template_dir} not found")
    
    def validate_terraform(self):
        """Validate Terraform configuration"""
        logger.info("🏗️ Validating Terraform configuration...")
        
        # Check for main Terraform files
        terraform_files = list(self.terraform_dir.rglob('*.tf'))
        if terraform_files:
            self.validation_results['passed'].append(f"Found {len(terraform_files)} Terraform files")
        else:
            self.validation_results['failed'].append("No Terraform files found")
        
        # Check for required modules
        modules_dir = self.terraform_dir / 'modules'
        if modules_dir.exists():
            module_dirs = [d for d in modules_dir.iterdir() if d.is_dir()]
            if module_dirs:
                self.validation_results['passed'].append(f"Found {len(module_dirs)} Terraform modules")
            else:
                self.validation_results['warnings'].append("No Terraform modules found")
        else:
            self.validation_results['warnings'].append("Terraform modules directory not found")
    
    def validate_cisco_requirements(self):
        """Validate Cisco-specific requirements"""
        logger.info("🔧 Validating Cisco requirements...")
        
        # Check for required environment variables
        required_env_vars = ['DNAC_HOST', 'ISE_HOST']
        for var in required_env_vars:
            if os.getenv(var):
                self.validation_results['passed'].append(f"Environment variable {var} is set")
            else:
                self.validation_results['warnings'].append(f"Environment variable {var} not set")
        
        # Check for Cisco-specific data models
        cisco_requirements = [
            'catalyst_center' in self.get_yaml_data('network_profiles.nac.yaml'),
            'catalyst_center' in self.get_yaml_data('network_settings.nac.yaml'),
            'catalyst_center' in self.get_yaml_data('fabric.nac.yaml')
        ]
        
        if all(cisco_requirements):
            self.validation_results['passed'].append("Cisco data models are properly configured")
        else:
            self.validation_results['failed'].append("Cisco data models are missing or incomplete")
    
    def get_yaml_data(self, filename):
        """Get YAML data from file"""
        file_path = self.data_dir / filename
        if file_path.exists():
            try:
                with open(file_path, 'r') as f:
                    return yaml.safe_load(f)
            except:
                return {}
        return {}
    
    def generate_validation_report(self):
        """Generate validation report"""
        logger.info("📋 Generating validation report...")
        
        # Create reports directory
        reports_dir = self.project_root / 'validation-reports'
        reports_dir.mkdir(exist_ok=True)
        
        # Generate JSON report
        report = {
            'timestamp': str(Path().cwd()),
            'validation_results': self.validation_results,
            'summary': {
                'total_passed': len(self.validation_results['passed']),
                'total_failed': len(self.validation_results['failed']),
                'total_warnings': len(self.validation_results['warnings']),
                'overall_status': 'PASSED' if len(self.validation_results['failed']) == 0 else 'FAILED'
            }
        }
        
        report_path = reports_dir / 'pre_deployment_validation.json'
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        # Generate text report
        text_report = self.generate_text_report()
        text_report_path = reports_dir / 'pre_deployment_validation.txt'
        with open(text_report_path, 'w') as f:
            f.write(text_report)
        
        logger.info(f"Validation report saved to {reports_dir}")
    
    def generate_text_report(self):
        """Generate human-readable text report"""
        report = []
        report.append("=" * 80)
        report.append("CISCO NETWORK AS CODE - PRE-DEPLOYMENT VALIDATION REPORT")
        report.append("=" * 80)
        report.append("")
        
        # Summary
        total_passed = len(self.validation_results['passed'])
        total_failed = len(self.validation_results['failed'])
        total_warnings = len(self.validation_results['warnings'])
        
        report.append(f"📊 SUMMARY:")
        report.append(f"  ✅ Passed: {total_passed}")
        report.append(f"  ❌ Failed: {total_failed}")
        report.append(f"  ⚠️  Warnings: {total_warnings}")
        report.append(f"  🎯 Overall Status: {'PASSED' if total_failed == 0 else 'FAILED'}")
        report.append("")
        
        # Passed validations
        if self.validation_results['passed']:
            report.append("✅ PASSED VALIDATIONS:")
            for item in self.validation_results['passed']:
                report.append(f"  • {item}")
            report.append("")
        
        # Failed validations
        if self.validation_results['failed']:
            report.append("❌ FAILED VALIDATIONS:")
            for item in self.validation_results['failed']:
                report.append(f"  • {item}")
            report.append("")
        
        # Warnings
        if self.validation_results['warnings']:
            report.append("⚠️  WARNINGS:")
            for item in self.validation_results['warnings']:
                report.append(f"  • {item}")
            report.append("")
        
        report.append("=" * 80)
        
        return "\n".join(report)

def main():
    """Main function"""
    validator = PreDeploymentValidator()
    
    try:
        success = validator.validate_all()
        
        if success:
            logger.info("✅ Pre-deployment validation completed successfully")
            sys.exit(0)
        else:
            logger.error("❌ Pre-deployment validation failed")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"❌ Validation error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
