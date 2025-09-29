#!/usr/bin/env python3
"""
Cisco Network as Code POC - Unit Tests for Terraform Modules
These tests verify that our Terraform modules work correctly
"""

import pytest
import json
import os
from pathlib import Path

class TestTerraformModules:
    """Test class for Terraform modules"""
    
    def test_catalyst_center_module_exists(self):
        """Test that Catalyst Center module exists and has required files"""
        module_path = Path("terraform/modules/catalyst-center")
        
        # Check if module directory exists
        assert module_path.exists(), "Catalyst Center module directory does not exist"
        
        # Check if required files exist
        required_files = ["main.tf", "variables.tf", "outputs.tf"]
        for file in required_files:
            file_path = module_path / file
            assert file_path.exists(), f"Required file {file} does not exist in Catalyst Center module"
    
    def test_ise_module_exists(self):
        """Test that ISE module exists and has required files"""
        module_path = Path("terraform/modules/ise")
        
        # Check if module directory exists
        assert module_path.exists(), "ISE module directory does not exist"
        
        # Check if required files exist
        required_files = ["main.tf", "variables.tf", "outputs.tf"]
        for file in required_files:
            file_path = module_path / file
            assert file_path.exists(), f"Required file {file} does not exist in ISE module"
    
    def test_lab_environment_exists(self):
        """Test that lab environment exists and has required files"""
        env_path = Path("terraform/environments/lab")
        
        # Check if environment directory exists
        assert env_path.exists(), "Lab environment directory does not exist"
        
        # Check if required files exist
        required_files = ["main.tf", "variables.tf"]
        for file in required_files:
            file_path = env_path / file
            assert file_path.exists(), f"Required file {file} does not exist in lab environment"
    
    def test_template_files_exist(self):
        """Test that template files exist"""
        template_path = Path("templates/ios-xe")
        
        # Check if template directory exists
        assert template_path.exists(), "IOS-XE template directory does not exist"
        
        # Check if basic switch template exists
        switch_template = template_path / "basic-switch.j2"
        assert switch_template.exists(), "Basic switch template does not exist"
    
    def test_data_models_exist(self):
        """Test that data model files exist"""
        data_path = Path("data")
        
        # Check if data directory exists
        assert data_path.exists(), "Data directory does not exist"
        
        # Check if device inventory exists
        device_inventory = data_path / "devices" / "device-inventory.yaml"
        assert device_inventory.exists(), "Device inventory file does not exist"
        
        # Check if site hierarchy exists
        site_hierarchy = data_path / "sites" / "site-hierarchy.yaml"
        assert site_hierarchy.exists(), "Site hierarchy file does not exist"
    
    def test_pipeline_files_exist(self):
        """Test that CI/CD pipeline files exist"""
        pipeline_path = Path("pipelines/gitlab-ci")
        
        # Check if pipeline directory exists
        assert pipeline_path.exists(), "GitLab CI pipeline directory does not exist"
        
        # Check if main pipeline file exists
        main_pipeline = pipeline_path / ".gitlab-ci.yml"
        assert main_pipeline.exists(), "Main GitLab CI pipeline file does not exist"
        
        # Check if deployment pipeline exists
        deploy_pipeline = pipeline_path / "deploy-network.yml"
        assert deploy_pipeline.exists(), "Deployment pipeline file does not exist"
        
        # Check if test pipeline exists
        test_pipeline = pipeline_path / "test-network.yml"
        assert test_pipeline.exists(), "Test pipeline file does not exist"
    
    def test_validation_scripts_exist(self):
        """Test that validation scripts exist"""
        validation_path = Path("pipelines/validation")
        
        # Check if validation directory exists
        assert validation_path.exists(), "Validation directory does not exist"
        
        # Check if verification script exists
        verify_script = validation_path / "verify_deployment.py"
        assert verify_script.exists(), "Deployment verification script does not exist"
    
    def test_lab_environment_files_exist(self):
        """Test that lab environment files exist"""
        lab_path = Path("lab")
        
        # Check if lab directory exists
        assert lab_path.exists(), "Lab directory does not exist"
        
        # Check if Docker configuration exists
        docker_path = lab_path / "docker"
        assert docker_path.exists(), "Docker lab directory does not exist"
        
        docker_compose = docker_path / "docker-compose.yml"
        assert docker_compose.exists(), "Docker Compose file does not exist"
        
        # Check if CML configuration exists
        cml_path = lab_path / "cml"
        assert cml_path.exists(), "CML lab directory does not exist"
        
        cml_config = cml_path / "cisco-nac-poc.yaml"
        assert cml_config.exists(), "CML configuration file does not exist"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
