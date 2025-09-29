#!/usr/bin/env python3
"""
Simple Configuration Preview Converter

This script converts the config_preview_fairfield.txt file into easy-to-read
network device configuration text, focusing on CLI commands and basic XML parsing.

Usage:
    python simple_config_converter.py [input_file] [output_file]
"""

import sys
import re
import argparse
from datetime import datetime
from collections import defaultdict


class SimpleConfigConverter:
    def __init__(self):
        self.cli_commands = []
        self.ap_assignments = defaultdict(list)
        self.xml_blocks = []
        
    def parse_file(self, filename):
        """Parse the configuration file and categorize different types of commands."""
        print(f"Parsing file: {filename}")
        
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Split content into lines for processing
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if not line:
                continue
                
            # Check if this is a CLI command
            if line.startswith('do ap name'):
                self._process_cli_command(line, line_num)
            
            # Check if this is XML content (simplified detection)
            elif line.startswith('<') and not line.startswith('<!'):
                self._process_xml_line(line, line_num)
    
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
    
    def _process_xml_line(self, line, line_num):
        """Process XML lines for basic information extraction."""
        # Extract policy names from XML
        if 'policy-name' in line:
            match = re.search(r'<policy-name><!\[CDATA\[([^\]]+)\]\]></policy-name>', line)
            if match:
                policy_name = match.group(1)
                self.xml_blocks.append({
                    'type': 'policy_name',
                    'name': policy_name,
                    'line': line_num
                })
        
        # Extract VLAN information
        elif 'vlan-id' in line:
            match = re.search(r'<vlan-id>(\d+)</vlan-id>', line)
            if match:
                vlan_id = match.group(1)
                self.xml_blocks.append({
                    'type': 'vlan_id',
                    'vlan_id': vlan_id,
                    'line': line_num
                })
        
        # Extract interface information
        elif 'interface-name' in line:
            match = re.search(r'<interface-name><!\[CDATA\[([^\]]+)\]\]></interface-name>', line)
            if match:
                interface_name = match.group(1)
                self.xml_blocks.append({
                    'type': 'interface_name',
                    'interface': interface_name,
                    'line': line_num
                })
    
    def generate_readable_config(self):
        """Generate human-readable configuration output."""
        output = []
        
        # Header
        output.append("=" * 80)
        output.append("CISCO WIRELESS NETWORK CONFIGURATION PREVIEW")
        output.append("=" * 80)
        output.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        output.append("")
        
        # Access Point Controller Assignments Summary
        if self.ap_assignments:
            output.append("ACCESS POINT CONTROLLER ASSIGNMENTS")
            output.append("-" * 50)
            output.append("")
            
            # Group by controller
            controller_groups = defaultdict(list)
            for ap_name, assignments in self.ap_assignments.items():
                for assignment in assignments:
                    if assignment['type'] == 'primary_controller':
                        controller_key = f"{assignment['controller']} ({assignment['ip']})"
                        controller_groups[controller_key].append(ap_name)
            
            for controller, aps in controller_groups.items():
                output.append(f"Controller: {controller}")
                output.append(f"  Access Points: {len(aps)}")
                output.append("")
        
        # Access Point Details
        if self.ap_assignments:
            output.append("ACCESS POINT DETAILS")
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
        
        # XML Configuration Summary
        if self.xml_blocks:
            output.append("XML CONFIGURATION SUMMARY")
            output.append("-" * 50)
            output.append("")
            
            # Group by type
            policy_names = [block for block in self.xml_blocks if block['type'] == 'policy_name']
            vlan_ids = [block for block in self.xml_blocks if block['type'] == 'vlan_id']
            interfaces = [block for block in self.xml_blocks if block['type'] == 'interface_name']
            
            if policy_names:
                output.append(f"Policy Names Found: {len(policy_names)}")
                # Show first 10 policy names as examples
                for policy in policy_names[:10]:
                    output.append(f"  - {policy['name']}")
                if len(policy_names) > 10:
                    output.append(f"  ... and {len(policy_names) - 10} more")
                output.append("")
            
            if vlan_ids:
                unique_vlans = set(block['vlan_id'] for block in vlan_ids)
                output.append(f"VLAN IDs Found: {len(unique_vlans)}")
                output.append(f"  VLANs: {', '.join(sorted(unique_vlans))}")
                output.append("")
            
            if interfaces:
                unique_interfaces = set(block['interface'] for block in interfaces)
                output.append(f"Interface Names Found: {len(unique_interfaces)}")
                for interface in sorted(unique_interfaces):
                    output.append(f"  - {interface}")
                output.append("")
        
        # CLI Commands Summary
        if self.cli_commands:
            output.append("CLI COMMANDS SUMMARY")
            output.append("-" * 50)
            output.append(f"Total CLI commands: {len(self.cli_commands)}")
            output.append("")
            
            # Show first 20 commands as examples
            output.append("Sample CLI Commands:")
            for cmd in self.cli_commands[:20]:
                output.append(f"  {cmd['command']}")
            if len(self.cli_commands) > 20:
                output.append(f"  ... and {len(self.cli_commands) - 20} more commands")
            output.append("")
        
        # Statistics
        output.append("CONFIGURATION STATISTICS")
        output.append("-" * 50)
        output.append(f"Total Access Points: {len(self.ap_assignments)}")
        output.append(f"CLI Commands: {len(self.cli_commands)}")
        output.append(f"XML Configuration Blocks: {len(self.xml_blocks)}")
        output.append("")
        
        return '\n'.join(output)
    
    def generate_cli_only_output(self):
        """Generate CLI commands only output."""
        output = []
        
        output.append("=" * 80)
        output.append("CISCO WIRELESS CLI COMMANDS")
        output.append("=" * 80)
        output.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        output.append("")
        
        # Group commands by AP
        ap_commands = defaultdict(list)
        for cmd in self.cli_commands:
            if 'ap name' in cmd['command']:
                # Extract AP name
                parts = cmd['command'].split()
                if len(parts) >= 4:
                    ap_name = parts[3]
                    ap_commands[ap_name].append(cmd)
        
        for ap_name, commands in sorted(ap_commands.items()):
            output.append(f"! Access Point: {ap_name}")
            for cmd in commands:
                output.append(cmd['command'])
            output.append("")
        
        return '\n'.join(output)


def main():
    parser = argparse.ArgumentParser(description='Convert config preview to readable format')
    parser.add_argument('input_file', nargs='?', 
                       default='/Users/ericbrown/Downloads/config_preview_fairfield.txt',
                       help='Input configuration file')
    parser.add_argument('output_file', nargs='?',
                       help='Output file (default: timestamped filename)')
    parser.add_argument('--cli-only', action='store_true',
                       help='Generate CLI commands only output')
    
    args = parser.parse_args()
    
    # Generate output filename if not provided
    if not args.output_file:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        suffix = '_cli_only' if args.cli_only else '_readable'
        args.output_file = f'/Users/ericbrown/cisco-network-as-code-poc/config_preview{suffix}_{timestamp}.txt'
    
    # Create converter and process file
    converter = SimpleConfigConverter()
    
    try:
        converter.parse_file(args.input_file)
        
        # Generate output based on mode
        if args.cli_only:
            readable_config = converter.generate_cli_only_output()
        else:
            readable_config = converter.generate_readable_config()
        
        # Write output file
        with open(args.output_file, 'w', encoding='utf-8') as f:
            f.write(readable_config)
        
        print(f"Configuration converted successfully!")
        print(f"Output written to: {args.output_file}")
        print(f"File size: {len(readable_config)} characters")
        
        # Print summary
        print(f"\nSummary:")
        print(f"  Access Points: {len(converter.ap_assignments)}")
        print(f"  CLI Commands: {len(converter.cli_commands)}")
        print(f"  XML Blocks: {len(converter.xml_blocks)}")
        
    except FileNotFoundError:
        print(f"Error: Input file '{args.input_file}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

