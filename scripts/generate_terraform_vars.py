#!/usr/bin/env python3
"""
Network as Code - Data Model to Terraform Variable Generator
Converts YAML network intent data models into Terraform variables
"""
import os
import yaml
import json
from pathlib import Path
from typing import Dict, List, Any

def load_network_intent() -> Dict[str, Any]:
    """Load all network intent YAML files"""
    intent_path = Path("data/network-intent")
    intent_data = {}
    
    yaml_files = ["sites.yaml", "network-services.yaml", "device-templates.yaml", "policies.yaml"]
    
    for yaml_file in yaml_files:
        file_path = intent_path / yaml_file
        if file_path.exists():
            with open(file_path, 'r') as f:
                data = yaml.safe_load(f)
                intent_data.update(data)
        else:
            print(f"⚠️  Warning: {yaml_file} not found")
    
    return intent_data

def convert_sites_to_terraform(sites: List[Dict]) -> List[Dict]:
    """Convert site data model to Terraform site structure"""
    terraform_sites = []
    
    for site in sites:
        tf_site = {
            "name": site["name"],
            "parent_name": "",
            "areas": []
        }
        
        for area in site.get("areas", []):
            tf_area = {
                "name": area["name"],
                "parent_name": site["name"],
                "buildings": []
            }
            
            for building in area.get("buildings", []):
                tf_building = {
                    "name": building["name"],
                    "parent_name": area["name"],
                    "address": building.get("address", ""),
                    "floors": []
                }
                
                for floor in building.get("floors", []):
                    tf_floor = {
                        "name": floor["name"],
                        "parent_name": building["name"],
                        "rf_model": floor.get("rf_model", "CUBE_AND_OFFICE"),
                        "width": floor.get("width", 50),
                        "length": floor.get("length", 50),
                        "height": floor.get("height", 10)
                    }
                    tf_building["floors"].append(tf_floor)
                
                tf_area["buildings"].append(tf_building)
            
            tf_site["areas"].append(tf_area)
        
        terraform_sites.append(tf_site)
    
    return terraform_sites

def convert_network_services_to_terraform(services: Dict) -> Dict[str, List]:
    """Convert network services to Terraform variables"""
    result = {
        "ip_pools": [],
        "network_profiles": [],
        "wireless_profiles": []
    }
    
    # Convert IP pools
    for pool in services.get("ip_pools", []):
        tf_pool = {
            "name": pool["name"],
            "description": f"IP pool for {pool['name']}",
            "ip_pool_cidr": pool["subnet"], 
            "gateway": pool["gateway"],
            "dhcp_server_ips": pool.get("dhcp_servers", []),
            "dns_server_ips": pool.get("dns_servers", [])
        }
        result["ip_pools"].append(tf_pool)
    
    # Convert network profiles
    for profile in services.get("network_profiles", []):
        tf_profile = {
            "name": profile["name"],
            "description": profile["description"],
            "site_name": profile["sites"][0] if profile.get("sites") else "",
            "dhcp_server_addresses": profile.get("dhcp_servers", []),
            "domain_name": profile.get("domain_name", "example.com")
        }
        result["network_profiles"].append(tf_profile)
    
    return result

def convert_templates_to_terraform(templates: Dict) -> Dict[str, List]:
    """Convert device templates to Terraform variables"""
    result = {
        "template_projects": [],
        "device_templates": []
    }
    
    for project in templates.get("projects", []):
        tf_project = {
            "name": project["name"],
            "description": project.get("description", "")
        }
        result["template_projects"].append(tf_project)
        
        for template in project.get("templates", []):
            tf_template = {
                "name": template["name"],
                "description": template.get("description", ""),
                "project_name": project["name"],
                "software_type": template.get("software_type", "IOS-XE"),
                "software_variant": "XE",
                "device_types": template.get("device_types", ["Switches and Hubs"]),
                "language": "JINJA",
                "template_content": template.get("template_content", ""),
                "template_params": [
                    {
                        "parameterName": param["name"],
                        "parameterType": "STRING",
                        "required": param.get("required", True),
                        "description": param.get("description", "")
                    }
                    for param in template.get("template_params", [])
                ]
            }
            result["device_templates"].append(tf_template)
    
    return result

def generate_terraform_vars(environment: str = "production") -> None:
    """Generate terraform.tfvars file from network intent data models"""
    print(f"🔄 Generating Terraform variables for {environment} environment...")
    
    # Load network intent
    intent_data = load_network_intent()
    
    if not intent_data:
        print("❌ No network intent data found")
        return
    
    # Convert data models to Terraform format
    terraform_vars = {}
    
    # Sites
    if "sites" in intent_data:
        terraform_vars["sites_from_intent"] = convert_sites_to_terraform(intent_data["sites"])
        print(f"   ✅ Converted {len(intent_data['sites'])} sites")
    
    # Network services
    if "network_services" in intent_data:
        services = convert_network_services_to_terraform(intent_data["network_services"])
        terraform_vars["ip_pools_from_intent"] = services["ip_pools"]
        terraform_vars["network_profiles_from_intent"] = services["network_profiles"]
        print(f"   ✅ Converted {len(services['ip_pools'])} IP pools and {len(services['network_profiles'])} network profiles")
    
    # Device templates
    if "device_templates" in intent_data:
        templates = convert_templates_to_terraform(intent_data["device_templates"])
        terraform_vars["template_projects_from_intent"] = templates["template_projects"]
        terraform_vars["device_templates_from_intent"] = templates["device_templates"]
        print(f"   ✅ Converted {len(templates['template_projects'])} template projects and {len(templates['device_templates'])} templates")
    
    # Write generated variables file
    output_path = Path(f"environments/{environment}/generated.auto.tfvars.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(terraform_vars, f, indent=2)
    
    print(f"✅ Generated {output_path}")
    print(f"🎯 Network intent data models converted to Terraform variables")

def main():
    """Main function"""
    import argparse
    parser = argparse.ArgumentParser(description="Generate Terraform variables from network intent data models")
    parser.add_argument("--environment", default="production", help="Target environment (default: production)")
    args = parser.parse_args()
    
    generate_terraform_vars(args.environment)

if __name__ == "__main__":
    main()
