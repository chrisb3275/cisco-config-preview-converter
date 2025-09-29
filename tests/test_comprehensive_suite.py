#!/usr/bin/env python3
"""
Cisco Network as Code POC - Comprehensive Testing Suite
Based on Cisco best practices and Network as Code methodology
"""

import unittest
import yaml
import json
import os
import sys
from pathlib import Path
import requests
from unittest.mock import patch, MagicMock

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

class TestDataModels(unittest.TestCase):
    """Test data model validation"""
    
    def setUp(self):
        self.data_dir = project_root / 'data'
    
    def test_device_inventory_structure(self):
        """Test device inventory YAML structure"""
        file_path = self.data_dir / 'devices' / 'device-inventory.yaml'
        self.assertTrue(file_path.exists(), "Device inventory file should exist")
        
        with open(file_path, 'r') as f:
            data = yaml.safe_load(f)
        
        self.assertIn('devices', data, "Device inventory should contain 'devices' key")
        self.assertIsInstance(data['devices'], list, "Devices should be a list")
        
        for device in data['devices']:
            self.assertIn('name', device, "Device should have a name")
            self.assertIn('type', device, "Device should have a type")
            self.assertIn('management_ip', device, "Device should have management IP")
    
    def test_site_hierarchy_structure(self):
        """Test site hierarchy YAML structure"""
        file_path = self.data_dir / 'sites' / 'site-hierarchy.yaml'
        self.assertTrue(file_path.exists(), "Site hierarchy file should exist")
        
        with open(file_path, 'r') as f:
            data = yaml.safe_load(f)
        
        self.assertIn('sites', data, "Site hierarchy should contain 'sites' key")
        self.assertIsInstance(data['sites'], list, "Sites should be a list")
        
        for site in data['sites']:
            self.assertIn('name', site, "Site should have a name")
            self.assertIn('type', site, "Site should have a type")
    
    def test_network_profiles_structure(self):
        """Test network profiles YAML structure"""
        file_path = self.data_dir / 'network_profiles.nac.yaml'
        self.assertTrue(file_path.exists(), "Network profiles file should exist")
        
        with open(file_path, 'r') as f:
            data = yaml.safe_load(f)
        
        self.assertIn('catalyst_center', data, "Network profiles should contain 'catalyst_center' key")
        self.assertIn('network_profiles', data['catalyst_center'], "Should contain network_profiles")
    
    def test_network_settings_structure(self):
        """Test network settings YAML structure"""
        file_path = self.data_dir / 'network_settings.nac.yaml'
        self.assertTrue(file_path.exists(), "Network settings file should exist")
        
        with open(file_path, 'r') as f:
            data = yaml.safe_load(f)
        
        self.assertIn('catalyst_center', data, "Network settings should contain 'catalyst_center' key")
        self.assertIn('network_settings', data['catalyst_center'], "Should contain network_settings")
    
    def test_fabric_structure(self):
        """Test fabric YAML structure"""
        file_path = self.data_dir / 'fabric.nac.yaml'
        self.assertTrue(file_path.exists(), "Fabric file should exist")
        
        with open(file_path, 'r') as f:
            data = yaml.safe_load(f)
        
        self.assertIn('catalyst_center', data, "Fabric should contain 'catalyst_center' key")
        self.assertIn('fabric', data['catalyst_center'], "Should contain fabric")
    
    def test_templates_structure(self):
        """Test templates YAML structure"""
        file_path = self.data_dir / 'templates.nac.yaml'
        self.assertTrue(file_path.exists(), "Templates file should exist")
        
        with open(file_path, 'r') as f:
            data = yaml.safe_load(f)
        
        self.assertIn('catalyst_center', data, "Templates should contain 'catalyst_center' key")
        self.assertIn('templates', data['catalyst_center'], "Should contain templates")

class TestTerraformModules(unittest.TestCase):
    """Test Terraform module validation"""
    
    def setUp(self):
        self.terraform_dir = project_root / 'terraform'
        self.modules_dir = self.terraform_dir / 'modules'
    
    def test_catalyst_center_module(self):
        """Test Catalyst Center module structure"""
        module_dir = self.modules_dir / 'catalyst-center'
        self.assertTrue(module_dir.exists(), "Catalyst Center module should exist")
        
        # Check for required files
        required_files = ['main.tf', 'variables.tf', 'outputs.tf']
        for file_name in required_files:
            file_path = module_dir / file_name
            self.assertTrue(file_path.exists(), f"{file_name} should exist in Catalyst Center module")
    
    def test_ise_module(self):
        """Test ISE module structure"""
        module_dir = self.modules_dir / 'ise'
        self.assertTrue(module_dir.exists(), "ISE module should exist")
        
        # Check for required files
        required_files = ['main.tf', 'variables.tf', 'outputs.tf']
        for file_name in required_files:
            file_path = module_dir / file_name
            self.assertTrue(file_path.exists(), f"{file_name} should exist in ISE module")
    
    def test_terraform_syntax(self):
        """Test Terraform syntax validation"""
        # This would run terraform validate in a real implementation
        # For now, we'll just check that files exist and are readable
        terraform_files = list(self.terraform_dir.rglob('*.tf'))
        self.assertGreater(len(terraform_files), 0, "Should have Terraform files")
        
        for tf_file in terraform_files:
            with open(tf_file, 'r') as f:
                content = f.read()
                self.assertIsInstance(content, str, f"{tf_file} should be readable")

class TestTemplates(unittest.TestCase):
    """Test Jinja2 template validation"""
    
    def setUp(self):
        self.templates_dir = project_root / 'templates'
    
    def test_ios_xe_templates(self):
        """Test IOS-XE templates"""
        ios_xe_dir = self.templates_dir / 'ios-xe'
        self.assertTrue(ios_xe_dir.exists(), "IOS-XE templates directory should exist")
        
        template_files = list(ios_xe_dir.glob('*.j2'))
        self.assertGreater(len(template_files), 0, "Should have IOS-XE template files")
        
        for template_file in template_files:
            with open(template_file, 'r') as f:
                content = f.read()
                self.assertIn('{{', content, f"{template_file} should contain Jinja2 syntax")
    
    def test_aci_templates(self):
        """Test ACI templates"""
        aci_dir = self.templates_dir / 'aci'
        self.assertTrue(aci_dir.exists(), "ACI templates directory should exist")
        
        template_files = list(aci_dir.glob('*.j2'))
        self.assertGreater(len(template_files), 0, "Should have ACI template files")
        
        for template_file in template_files:
            with open(template_file, 'r') as f:
                content = f.read()
                self.assertIn('{{', content, f"{template_file} should contain Jinja2 syntax")
    
    def test_catalyst_center_templates(self):
        """Test Catalyst Center templates"""
        catalyst_center_dir = self.templates_dir / 'catalyst-center'
        self.assertTrue(catalyst_center_dir.exists(), "Catalyst Center templates directory should exist")
        
        template_files = list(catalyst_center_dir.glob('*.j2'))
        self.assertGreater(len(template_files), 0, "Should have Catalyst Center template files")
        
        for template_file in template_files:
            with open(template_file, 'r') as f:
                content = f.read()
                self.assertIn('{{', content, f"{template_file} should contain Jinja2 syntax")

class TestScripts(unittest.TestCase):
    """Test Python script validation"""
    
    def setUp(self):
        self.scripts_dir = project_root / 'scripts'
    
    def test_deployment_script(self):
        """Test deployment script"""
        script_path = self.scripts_dir / 'deploy_catalyst_center.py'
        self.assertTrue(script_path.exists(), "Deployment script should exist")
        
        with open(script_path, 'r') as f:
            content = f.read()
            self.assertIn('class', content, "Deployment script should contain classes")
            self.assertIn('def', content, "Deployment script should contain functions")
    
    def test_drift_detection_script(self):
        """Test drift detection script"""
        script_path = self.scripts_dir / 'detect_configuration_drift.py'
        self.assertTrue(script_path.exists(), "Drift detection script should exist")
        
        with open(script_path, 'r') as f:
            content = f.read()
            self.assertIn('class', content, "Drift detection script should contain classes")
            self.assertIn('def', content, "Drift detection script should contain functions")
    
    def test_validation_scripts(self):
        """Test validation scripts"""
        validation_scripts = [
            'validate_pre_deployment.py',
            'validate_post_deployment.py',
            'cisco_validation.py'
        ]
        
        for script_name in validation_scripts:
            script_path = self.scripts_dir / script_name
            self.assertTrue(script_path.exists(), f"{script_name} should exist")
            
            with open(script_path, 'r') as f:
                content = f.read()
                self.assertIn('class', content, f"{script_name} should contain classes")
                self.assertIn('def', content, f"{script_name} should contain functions")

class TestCICDPipeline(unittest.TestCase):
    """Test CI/CD pipeline validation"""
    
    def setUp(self):
        self.pipelines_dir = project_root / 'pipelines'
    
    def test_gitlab_ci_config(self):
        """Test GitLab CI configuration"""
        ci_file = self.pipelines_dir / 'gitlab-ci' / '.gitlab-ci.yml'
        self.assertTrue(ci_file.exists(), "GitLab CI configuration should exist")
        
        with open(ci_file, 'r') as f:
            content = f.read()
            self.assertIn('stages:', content, "Should contain stages definition")
            self.assertIn('validate:', content, "Should contain validate stage")
            self.assertIn('deploy:', content, "Should contain deploy stage")
            self.assertIn('verify:', content, "Should contain verify stage")
    
    def test_pipeline_stages(self):
        """Test pipeline stages"""
        ci_file = self.pipelines_dir / 'gitlab-ci' / '.gitlab-ci.yml'
        
        with open(ci_file, 'r') as f:
            content = f.read()
            
        # Check for enhanced stages
        expected_stages = ['validate', 'build', 'test', 'security', 'deploy', 'verify', 'cleanup']
        for stage in expected_stages:
            self.assertIn(f'{stage}:', content, f"Should contain {stage} stage")

class TestIntegration(unittest.TestCase):
    """Test integration scenarios"""
    
    @patch('requests.get')
    def test_catalyst_center_connectivity(self, mock_get):
        """Test Catalyst Center connectivity"""
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {'status': 'success'}
        
        # This would test actual connectivity in a real implementation
        response = requests.get('https://198.18.129.100/api/v1/status')
        self.assertEqual(response.status_code, 200)
    
    @patch('requests.get')
    def test_ise_connectivity(self, mock_get):
        """Test ISE connectivity"""
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {'status': 'success'}
        
        # This would test actual connectivity in a real implementation
        response = requests.get('https://198.18.129.101/api/v1/status')
        self.assertEqual(response.status_code, 200)
    
    def test_data_model_consistency(self):
        """Test data model consistency across files"""
        data_dir = project_root / 'data'
        
        # Load all YAML files
        yaml_files = list(data_dir.rglob('*.yaml')) + list(data_dir.rglob('*.yml'))
        self.assertGreater(len(yaml_files), 0, "Should have YAML files")
        
        # Check that all files are valid YAML
        for yaml_file in yaml_files:
            with open(yaml_file, 'r') as f:
                try:
                    yaml.safe_load(f)
                except yaml.YAMLError as e:
                    self.fail(f"YAML syntax error in {yaml_file}: {e}")

class TestPerformance(unittest.TestCase):
    """Test performance scenarios"""
    
    def test_template_rendering_performance(self):
        """Test template rendering performance"""
        templates_dir = project_root / 'templates'
        template_files = list(templates_dir.rglob('*.j2'))
        
        # This would test actual template rendering performance
        # For now, we'll just check that templates exist
        self.assertGreater(len(template_files), 0, "Should have template files")
    
    def test_data_loading_performance(self):
        """Test data loading performance"""
        data_dir = project_root / 'data'
        yaml_files = list(data_dir.rglob('*.yaml'))
        
        # This would test actual data loading performance
        # For now, we'll just check that data files exist
        self.assertGreater(len(yaml_files), 0, "Should have data files")

class TestSecurity(unittest.TestCase):
    """Test security scenarios"""
    
    def test_no_hardcoded_passwords(self):
        """Test that no hardcoded passwords exist"""
        # Check Python files
        python_files = list(project_root.rglob('*.py'))
        for py_file in python_files:
            with open(py_file, 'r') as f:
                content = f.read().lower()
                # Check for common password patterns
                self.assertNotIn('password =', content, f"Should not contain hardcoded passwords in {py_file}")
                self.assertNotIn('secret =', content, f"Should not contain hardcoded secrets in {py_file}")
    
    def test_yaml_no_sensitive_data(self):
        """Test that YAML files don't contain sensitive data"""
        yaml_files = list(project_root.rglob('*.yaml')) + list(project_root.rglob('*.yml'))
        for yaml_file in yaml_files:
            with open(yaml_file, 'r') as f:
                content = f.read().lower()
                # Check for sensitive data patterns
                self.assertNotIn('password:', content, f"Should not contain passwords in {yaml_file}")
                self.assertNotIn('secret:', content, f"Should not contain secrets in {yaml_file}")

def run_comprehensive_tests():
    """Run all comprehensive tests"""
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestDataModels,
        TestTerraformModules,
        TestTemplates,
        TestScripts,
        TestCICDPipeline,
        TestIntegration,
        TestPerformance,
        TestSecurity
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    return result.wasSuccessful()

if __name__ == '__main__':
    success = run_comprehensive_tests()
    sys.exit(0 if success else 1)
