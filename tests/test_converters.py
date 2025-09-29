#!/usr/bin/env python3
"""
Unit tests for the Cisco Configuration Converter scripts.
"""

import unittest
import tempfile
import os
import sys
from io import StringIO

# Add the scripts directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from simple_config_converter import SimpleConfigConverter


class TestSimpleConfigConverter(unittest.TestCase):
    """Test cases for SimpleConfigConverter."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.converter = SimpleConfigConverter()
    
    def test_cli_command_parsing(self):
        """Test parsing of CLI commands."""
        test_commands = [
            'do ap name test-ap-01 controller primary "controller-01" 192.168.1.10',
            'do ap name test-ap-01 no controller secondary secondary',
            'do ap name test-ap-02 controller primary "controller-02" 192.168.1.11',
            'do ap name test-ap-02 no controller secondary secondary'
        ]
        
        for i, cmd in enumerate(test_commands, 1):
            self.converter._process_cli_command(cmd, i)
        
        # Check that commands were parsed
        self.assertEqual(len(self.converter.cli_commands), 4)
        self.assertEqual(len(self.converter.ap_assignments), 2)
        
        # Check AP assignments
        self.assertIn('test-ap-01', self.converter.ap_assignments)
        self.assertIn('test-ap-02', self.converter.ap_assignments)
        
        # Check controller assignment
        ap01_assignments = self.converter.ap_assignments['test-ap-01']
        primary_controller = next(
            (a for a in ap01_assignments if a['type'] == 'primary_controller'), 
            None
        )
        self.assertIsNotNone(primary_controller)
        self.assertEqual(primary_controller['controller'], 'controller-01')
        self.assertEqual(primary_controller['ip'], '192.168.1.10')
    
    def test_xml_parsing(self):
        """Test parsing of XML configuration."""
        test_xml_lines = [
            '<policy-name><![CDATA[Test_Policy_001]]></policy-name>',
            '<vlan-id>100</vlan-id>',
            '<interface-name><![CDATA[GUEST]]></interface-name>',
            '<policy-name><![CDATA[Test_Policy_002]]></policy-name>',
            '<vlan-id>200</vlan-id>'
        ]
        
        for i, line in enumerate(test_xml_lines, 1):
            self.converter._process_xml_line(line, i)
        
        # Check that XML blocks were parsed
        self.assertEqual(len(self.converter.xml_blocks), 5)
        
        # Check policy names
        policy_blocks = [b for b in self.converter.xml_blocks if b['type'] == 'policy_name']
        self.assertEqual(len(policy_blocks), 2)
        self.assertEqual(policy_blocks[0]['name'], 'Test_Policy_001')
        self.assertEqual(policy_blocks[1]['name'], 'Test_Policy_002')
        
        # Check VLAN IDs
        vlan_blocks = [b for b in self.converter.xml_blocks if b['type'] == 'vlan_id']
        self.assertEqual(len(vlan_blocks), 2)
        self.assertEqual(vlan_blocks[0]['vlan_id'], '100')
        self.assertEqual(vlan_blocks[1]['vlan_id'], '200')
        
        # Check interface names
        interface_blocks = [b for b in self.converter.xml_blocks if b['type'] == 'interface_name']
        self.assertEqual(len(interface_blocks), 1)
        self.assertEqual(interface_blocks[0]['interface'], 'GUEST')
    
    def test_file_parsing(self):
        """Test parsing of a complete file."""
        test_content = """do ap name test-ap-01 controller primary "controller-01" 192.168.1.10
do ap name test-ap-01 no controller secondary secondary
<policy-name><![CDATA[Test_Policy]]></policy-name>
<vlan-id>100</vlan-id>
do ap name test-ap-02 controller primary "controller-02" 192.168.1.11
do ap name test-ap-02 no controller secondary secondary
<interface-name><![CDATA[GUEST]]></interface-name>
"""
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write(test_content)
            temp_file = f.name
        
        try:
            # Parse the file
            self.converter.parse_file(temp_file)
            
            # Check results
            self.assertEqual(len(self.converter.cli_commands), 4)
            self.assertEqual(len(self.converter.ap_assignments), 2)
            self.assertEqual(len(self.converter.xml_blocks), 3)
            
        finally:
            # Clean up
            os.unlink(temp_file)
    
    def test_readable_config_generation(self):
        """Test generation of readable configuration."""
        # Set up test data
        self.converter.ap_assignments['test-ap-01'] = [
            {'type': 'primary_controller', 'controller': 'controller-01', 'ip': '192.168.1.10'},
            {'type': 'remove_secondary'}
        ]
        self.converter.cli_commands = [
            {'command': 'do ap name test-ap-01 controller primary "controller-01" 192.168.1.10', 'line': 1}
        ]
        self.converter.xml_blocks = [
            {'type': 'policy_name', 'name': 'Test_Policy', 'line': 2}
        ]
        
        # Generate readable config
        config = self.converter.generate_readable_config()
        
        # Check that key elements are present
        self.assertIn('CISCO WIRELESS NETWORK CONFIGURATION PREVIEW', config)
        self.assertIn('ACCESS POINT CONTROLLER ASSIGNMENTS', config)
        self.assertIn('test-ap-01', config)
        self.assertIn('controller-01', config)
        self.assertIn('192.168.1.10', config)
        self.assertIn('CONFIGURATION STATISTICS', config)
    
    def test_cli_only_generation(self):
        """Test generation of CLI-only configuration."""
        # Set up test data
        self.converter.cli_commands = [
            {'command': 'do ap name test-ap-01 controller primary "controller-01" 192.168.1.10', 'line': 1},
            {'command': 'do ap name test-ap-01 no controller secondary secondary', 'line': 2}
        ]
        
        # Generate CLI-only config
        config = self.converter.generate_cli_only_output()
        
        # Check that key elements are present
        self.assertIn('CISCO WIRELESS CLI COMMANDS', config)
        self.assertIn('! Access Point: test-ap-01', config)
        self.assertIn('do ap name test-ap-01 controller primary', config)
        self.assertIn('do ap name test-ap-01 no controller secondary', config)


class TestConfigPreviewConverter(unittest.TestCase):
    """Test cases for ConfigPreviewConverter (if needed)."""
    
    def test_import(self):
        """Test that the full converter can be imported."""
        try:
            from config_preview_converter import ConfigPreviewConverter
            converter = ConfigPreviewConverter()
            self.assertIsNotNone(converter)
        except ImportError:
            self.skipTest("ConfigPreviewConverter not available")


if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2)
