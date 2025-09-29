#!/usr/bin/env python3
"""
Configuration Preview Converter

This script converts the config_preview_fairfield.txt file into easy-to-read
network device configuration text. It handles both CLI commands and XML/YANG
configuration data.

Usage:
    python config_preview_converter.py [input_file] [output_file]

If no arguments provided, uses default input file and creates timestamped output.
"""

import sys
import re
import xml.etree.ElementTree as ET
from datetime import datetime
from collections import defaultdict, OrderedDict
import argparse


class ConfigPreviewConverter:
    def __init__(self):
        self.cli_commands = []
        self.wireless_policies = []
        self.flex_policies = []
        self.wlan_policies = []
        self.vlan_configs = []
        self.ap_assignments = defaultdict(list)
        
    def parse_file(self, filename):
        """Parse the configuration file and categorize different types of commands."""
        print(f"Parsing file: {filename}")
        
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Split content into lines for processing
        lines = content.split('\n')
        
        current_xml_block = []
        in_xml_block = False
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if not line:
                continue
                
            # Check if this is a CLI command
            if line.startswith('do ap name'):
                self._process_cli_command(line, line_num)
            
            # Check if this is XML content
            elif line.startswith('<') and not line.startswith('<!'):
                in_xml_block = True
                current_xml_block.append(line)
                
                # Check if this is the end of an XML block
                if line.endswith('>') and ('</' in line or line.endswith('/>')):
                    self._process_xml_block('\n'.join(current_xml_block), line_num)
                    current_xml_block = []
                    in_xml_block = False
            
            # Continue building XML block
            elif in_xml_block:
                current_xml_block.append(line)
                
                # Check for end of XML block
                if line.endswith('>') and ('</' in line or line.endswith('/>')):
                    self._process_xml_block('\n'.join(current_xml_block), line_num)
                    current_xml_block = []
                    in_xml_block = False
        
        print(f"Parsed {len(self.cli_commands)} CLI commands")
        print(f"Parsed {len(self.wireless_policies)} wireless policies")
        print(f"Parsed {len(self.flex_policies)} flex policies")
        print(f"Parsed {len(self.wlan_policies)} WLAN policies")
    
    def _process_cli_command(self, line, line_num):
        """Process Cisco CLI commands."""
        # Extract AP name and controller information
        match = re.match(r'do ap name (\S+) controller primary "([^"]+)" (\S+)', line)
        if match:
            ap_name, controller_name, controller_ip = match.groups()
            self.ap_assignments[ap_name].append({
                'type': 'primary_controller',
                'controller': controller_name,
                'ip': controller_ip,
                'line': line_num
            })
        
        # Check for secondary controller removal
        elif 'no controller secondary secondary' in line:
            ap_name = line.split()[3]  # Extract AP name
            self.ap_assignments[ap_name].append({
                'type': 'remove_secondary',
                'line': line_num
            })
        
        self.cli_commands.append({
            'command': line,
            'line': line_num
        })
    
    def _process_xml_block(self, xml_content, line_num):
        """Process XML configuration blocks."""
        try:
            # Clean up the XML content
            xml_content = xml_content.strip()
            
            # Handle different types of XML blocks
            if 'flex-cfg-data' in xml_content:
                self._process_flex_policy(xml_content, line_num)
            elif 'wlan-cfg-data' in xml_content:
                self._process_wlan_policy(xml_content, line_num)
            elif 'wireless-cfg-data' in xml_content:
                self._process_wireless_policy(xml_content, line_num)
                
        except ET.ParseError as e:
            print(f"XML Parse Error at line {line_num}: {e}")
        except Exception as e:
            print(f"Error processing XML at line {line_num}: {e}")
    
    def _process_flex_policy(self, xml_content, line_num):
        """Process flex policy XML blocks."""
        try:
            root = ET.fromstring(xml_content)
            
            # Extract policy information
            policy_entries = root.findall('.//flex-policy-entry')
            for entry in policy_entries:
                policy_name_elem = entry.find('policy-name')
                if policy_name_elem is not None:
                    policy_name = policy_name_elem.text.strip()
                    
                    # Extract VLAN configurations
                    vlan_configs = []
                    vlan_entries = entry.findall('.//if-name-vlan-id')
                    for vlan_entry in vlan_entries:
                        interface_elem = vlan_entry.find('interface-name')
                        vlan_id_elem = vlan_entry.find('vlan-id')
                        operation = vlan_entry.get('nc:operation', 'create')
                        
                        if interface_elem is not None and vlan_id_elem is not None:
                            vlan_configs.append({
                                'interface': interface_elem.text.strip(),
                                'vlan_id': vlan_id_elem.text.strip(),
                                'operation': operation
                            })
                    
                    self.flex_policies.append({
                        'policy_name': policy_name,
                        'vlan_configs': vlan_configs,
                        'line': line_num
                    })
                    
        except Exception as e:
            print(f"Error processing flex policy at line {line_num}: {e}")
    
    def _process_wlan_policy(self, xml_content, line_num):
        """Process WLAN policy XML blocks."""
        try:
            root = ET.fromstring(xml_content)
            
            # Extract policy list entries
            policy_entries = root.findall('.//policy-list-entry')
            for entry in policy_entries:
                tag_name_elem = entry.find('tag-name')
                operation = entry.get('nc:operation', 'create')
                
                if tag_name_elem is not None:
                    tag_name = tag_name_elem.text.strip()
                    self.wlan_policies.append({
                        'tag_name': tag_name,
                        'operation': operation,
                        'line': line_num
                    })
                    
        except Exception as e:
            print(f"Error processing WLAN policy at line {line_num}: {e}")
    
    def _process_wireless_policy(self, xml_content, line_num):
        """Process wireless policy XML blocks."""
        try:
            root = ET.fromstring(xml_content)
            
            # Extract policy information
            policy_entries = root.findall('.//policy-entry')
            for entry in policy_entries:
                policy_name_elem = entry.find('policy-name')
                if policy_name_elem is not None:
                    policy_name = policy_name_elem.text.strip()
                    
                    # Extract additional policy details
                    policy_details = {}
                    for child in entry:
                        if child.tag != 'policy-name':
                            policy_details[child.tag] = child.text.strip() if child.text else ''
                    
                    self.wireless_policies.append({
                        'policy_name': policy_name,
                        'details': policy_details,
                        'line': line_num
                    })
                    
        except Exception as e:
            print(f"Error processing wireless policy at line {line_num}: {e}")
    
    def generate_readable_config(self):
        """Generate human-readable configuration output."""
        output = []
        
        # Header
        output.append("=" * 80)
        output.append("CISCO WIRELESS NETWORK CONFIGURATION PREVIEW")
        output.append("=" * 80)
        output.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        output.append("")
        
        # Access Point Controller Assignments
        if self.ap_assignments:
            output.append("ACCESS POINT CONTROLLER ASSIGNMENTS")
            output.append("-" * 50)
            output.append("")
            
            for ap_name, assignments in sorted(self.ap_assignments.items()):
                output.append(f"Access Point: {ap_name}")
                for assignment in assignments:
                    if assignment['type'] == 'primary_controller':
                        output.append(f"  Primary Controller: {assignment['controller']} ({assignment['ip']})")
                    elif assignment['type'] == 'remove_secondary':
                        output.append(f"  Secondary Controller: Removed")
                output.append("")
        
        # Flex Policies
        if self.flex_policies:
            output.append("FLEX POLICIES")
            output.append("-" * 50)
            output.append("")
            
            for policy in self.flex_policies:
                output.append(f"Policy: {policy['policy_name']}")
                for vlan_config in policy['vlan_configs']:
                    operation = "DELETE" if vlan_config['operation'] == 'delete' else "CREATE"
                    output.append(f"  {operation}: Interface {vlan_config['interface']} -> VLAN {vlan_config['vlan_id']}")
                output.append("")
        
        # WLAN Policies
        if self.wlan_policies:
            output.append("WLAN POLICIES")
            output.append("-" * 50)
            output.append("")
            
            # Group by operation
            create_policies = [p for p in self.wlan_policies if p['operation'] != 'delete']
            delete_policies = [p for p in self.wlan_policies if p['operation'] == 'delete']
            
            if create_policies:
                output.append("Policies to CREATE:")
                for policy in create_policies:
                    output.append(f"  - {policy['tag_name']}")
                output.append("")
            
            if delete_policies:
                output.append("Policies to DELETE:")
                for policy in delete_policies:
                    output.append(f"  - {policy['tag_name']}")
                output.append("")
        
        # Wireless Policies
        if self.wireless_policies:
            output.append("WIRELESS POLICIES")
            output.append("-" * 50)
            output.append("")
            
            for policy in self.wireless_policies:
                output.append(f"Policy: {policy['policy_name']}")
                for key, value in policy['details'].items():
                    output.append(f"  {key}: {value}")
                output.append("")
        
        # CLI Commands Summary
        if self.cli_commands:
            output.append("CLI COMMANDS SUMMARY")
            output.append("-" * 50)
            output.append(f"Total CLI commands: {len(self.cli_commands)}")
            output.append("")
            
            # Group commands by type
            ap_commands = [cmd for cmd in self.cli_commands if 'ap name' in cmd['command']]
            output.append(f"Access Point configuration commands: {len(ap_commands)}")
            output.append("")
        
        # Statistics
        output.append("CONFIGURATION STATISTICS")
        output.append("-" * 50)
        output.append(f"Total Access Points: {len(self.ap_assignments)}")
        output.append(f"Flex Policies: {len(self.flex_policies)}")
        output.append(f"WLAN Policies: {len(self.wlan_policies)}")
        output.append(f"Wireless Policies: {len(self.wireless_policies)}")
        output.append(f"CLI Commands: {len(self.cli_commands)}")
        output.append("")
        
        return '\n'.join(output)
    
    def generate_detailed_cli_commands(self):
        """Generate detailed CLI commands section."""
        output = []
        
        output.append("DETAILED CLI COMMANDS")
        output.append("=" * 80)
        output.append("")
        
        # Group AP commands by AP name
        ap_commands = defaultdict(list)
        for cmd in self.cli_commands:
            if 'ap name' in cmd['command']:
                # Extract AP name
                parts = cmd['command'].split()
                if len(parts) >= 4:
                    ap_name = parts[3]
                    ap_commands[ap_name].append(cmd)
        
        for ap_name, commands in sorted(ap_commands.items()):
            output.append(f"Access Point: {ap_name}")
            output.append("-" * 40)
            for cmd in commands:
                output.append(f"  {cmd['command']}")
            output.append("")
        
        return '\n'.join(output)


def main():
    parser = argparse.ArgumentParser(description='Convert config preview to readable format')
    parser.add_argument('input_file', nargs='?', 
                       default='/Users/ericbrown/Downloads/config_preview_fairfield.txt',
                       help='Input configuration file')
    parser.add_argument('output_file', nargs='?',
                       help='Output file (default: timestamped filename)')
    parser.add_argument('--detailed', action='store_true',
                       help='Include detailed CLI commands in output')
    
    args = parser.parse_args()
    
    # Generate output filename if not provided
    if not args.output_file:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        args.output_file = f'/Users/ericbrown/cisco-network-as-code-poc/config_preview_readable_{timestamp}.txt'
    
    # Create converter and process file
    converter = ConfigPreviewConverter()
    
    try:
        converter.parse_file(args.input_file)
        
        # Generate readable configuration
        readable_config = converter.generate_readable_config()
        
        # Add detailed CLI commands if requested
        if args.detailed:
            detailed_commands = converter.generate_detailed_cli_commands()
            readable_config += "\n\n" + detailed_commands
        
        # Write output file
        with open(args.output_file, 'w', encoding='utf-8') as f:
            f.write(readable_config)
        
        print(f"Configuration converted successfully!")
        print(f"Output written to: {args.output_file}")
        print(f"File size: {len(readable_config)} characters")
        
    except FileNotFoundError:
        print(f"Error: Input file '{args.input_file}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

