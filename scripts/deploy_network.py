#!/usr/bin/env python3
"""
Cisco Network as Code POC - Network Deployment Script
This script deploys the entire network infrastructure using Terraform
"""

import subprocess
import sys
import os
import time
from pathlib import Path

class NetworkDeployer:
    """Network deployment manager"""
    
    def __init__(self, environment: str = "lab"):
        """
        Initialize the deployer
        """
        self.environment = environment
        self.terraform_dir = Path(f"terraform/environments/{environment}")
        self.working_dir = Path.cwd()
        
    def run_command(self, command: str, cwd: Path = None) -> bool:
        """
        Run a shell command and return success status
        """
        try:
            if cwd is None:
                cwd = self.working_dir
                
            print(f"🔧 Running: {command}")
            result = subprocess.run(
                command, 
                shell=True, 
                cwd=cwd, 
                capture_output=True, 
                text=True
            )
            
            if result.returncode == 0:
                print(f"✅ Command succeeded")
                if result.stdout:
                    print(f"Output: {result.stdout}")
                return True
            else:
                print(f"❌ Command failed with return code {result.returncode}")
                if result.stderr:
                    print(f"Error: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ Command execution failed: {e}")
            return False
    
    def check_prerequisites(self) -> bool:
        """
        Check if all prerequisites are met
        """
        print("🔍 Checking prerequisites...")
        
        # Check if Terraform is installed
        if not self.run_command("terraform --version"):
            print("❌ Terraform is not installed or not in PATH")
            return False
        
        # Check if environment directory exists
        if not self.terraform_dir.exists():
            print(f"❌ Environment directory {self.terraform_dir} does not exist")
            return False
        
        # Check if required files exist
        required_files = ["main.tf", "variables.tf"]
        for file in required_files:
            file_path = self.terraform_dir / file
            if not file_path.exists():
                print(f"❌ Required file {file} does not exist in {self.terraform_dir}")
                return False
        
        print("✅ All prerequisites met")
        return True
    
    def initialize_terraform(self) -> bool:
        """
        Initialize Terraform
        """
        print("🚀 Initializing Terraform...")
        
        if not self.run_command("terraform init", cwd=self.terraform_dir):
            print("❌ Terraform initialization failed")
            return False
        
        print("✅ Terraform initialized successfully")
        return True
    
    def validate_configuration(self) -> bool:
        """
        Validate Terraform configuration
        """
        print("🔍 Validating Terraform configuration...")
        
        if not self.run_command("terraform validate", cwd=self.terraform_dir):
            print("❌ Terraform validation failed")
            return False
        
        print("✅ Terraform configuration is valid")
        return True
    
    def plan_deployment(self) -> bool:
        """
        Create Terraform plan
        """
        print("📋 Creating Terraform plan...")
        
        if not self.run_command("terraform plan -out=tfplan", cwd=self.terraform_dir):
            print("❌ Terraform planning failed")
            return False
        
        print("✅ Terraform plan created successfully")
        return True
    
    def apply_deployment(self) -> bool:
        """
        Apply Terraform configuration
        """
        print("🚀 Applying Terraform configuration...")
        
        if not self.run_command("terraform apply -auto-approve tfplan", cwd=self.terraform_dir):
            print("❌ Terraform deployment failed")
            return False
        
        print("✅ Terraform deployment completed successfully")
        return True
    
    def verify_deployment(self) -> bool:
        """
        Verify deployment
        """
        print("🔍 Verifying deployment...")
        
        # Run verification script
        verify_script = Path("pipelines/validation/verify_deployment.py")
        if verify_script.exists():
            if not self.run_command(f"python {verify_script}"):
                print("❌ Deployment verification failed")
                return False
        else:
            print("⚠️  Verification script not found, skipping verification")
        
        print("✅ Deployment verification completed")
        return True
    
    def deploy(self) -> bool:
        """
        Deploy the entire network
        """
        print("🚀 Starting Network as Code deployment...")
        print("=" * 50)
        
        # Step 1: Check prerequisites
        if not self.check_prerequisites():
            return False
        
        # Step 2: Initialize Terraform
        if not self.initialize_terraform():
            return False
        
        # Step 3: Validate configuration
        if not self.validate_configuration():
            return False
        
        # Step 4: Create plan
        if not self.plan_deployment():
            return False
        
        # Step 5: Apply configuration
        if not self.apply_deployment():
            return False
        
        # Step 6: Verify deployment
        if not self.verify_deployment():
            return False
        
        print("=" * 50)
        print("🎉 Network deployment completed successfully!")
        return True
    
    def destroy(self) -> bool:
        """
        Destroy the network infrastructure
        """
        print("🗑️  Destroying network infrastructure...")
        
        if not self.run_command("terraform destroy -auto-approve", cwd=self.terraform_dir):
            print("❌ Network destruction failed")
            return False
        
        print("✅ Network infrastructure destroyed successfully")
        return True

def main():
    """
    Main function
    """
    import argparse
    
    parser = argparse.ArgumentParser(description="Deploy Network as Code infrastructure")
    parser.add_argument("--environment", default="lab", help="Environment to deploy")
    parser.add_argument("--action", choices=["deploy", "destroy"], default="deploy", help="Action to perform")
    
    args = parser.parse_args()
    
    deployer = NetworkDeployer(args.environment)
    
    if args.action == "deploy":
        success = deployer.deploy()
    elif args.action == "destroy":
        success = deployer.destroy()
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
