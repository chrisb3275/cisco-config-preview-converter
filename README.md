# Cisco Configuration Preview Converter

A Python tool to convert Cisco wireless configuration preview files into easy-to-read network device configuration text. This tool processes both CLI commands and XML/YANG configuration data to generate human-readable summaries and CLI-ready commands.

## 🚀 Features

- **Dual Processing**: Handles both CLI commands and XML/YANG configuration data
- **Multiple Output Formats**: Readable summaries and CLI-only commands
- **High Performance**: Efficiently processes large configuration files (40K+ lines)
- **Error Resilient**: Continues processing despite malformed XML sections
- **Zero Dependencies**: Uses only Python standard library
- **Easy to Use**: Simple command-line interface

## 📋 Requirements

- Python 3.6 or higher
- No external dependencies

## 🛠️ Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/cisco-config-converter.git
cd cisco-config-converter
```

2. Make scripts executable:
```bash
chmod +x scripts/*.py
```

## 🎯 Quick Start

### Basic Usage
```bash
# Convert configuration file to readable format
python3 scripts/simple_config_converter.py

# Generate CLI commands only (ready for device application)
python3 scripts/simple_config_converter.py --cli-only

# Specify custom input/output files
python3 scripts/simple_config_converter.py input_file.txt output_file.txt
```

### Full-Featured Version
```bash
# Use the comprehensive converter with detailed output
python3 scripts/config_preview_converter.py --detailed
```

## 📁 Repository Structure

```
cisco-config-converter/
├── scripts/
│   ├── config_preview_converter.py    # Full-featured converter
│   └── simple_config_converter.py     # Simplified converter (recommended)
├── examples/
│   └── sample_config.txt              # Example configuration file
├── tests/
│   └── test_converters.py             # Unit tests
├── README.md                          # This file
├── LICENSE                            # MIT License
└── requirements.txt                   # Python requirements
```

## 📊 Supported Input Formats

### CLI Commands
```bash
do ap name AP_NAME controller primary "CONTROLLER_NAME" IP_ADDRESS
do ap name AP_NAME no controller secondary secondary
```

### XML Configuration
```xml
<policy-name><![CDATA[POLICY_NAME]]></policy-name>
<vlan-id>VLAN_ID</vlan-id>
<interface-name><![CDATA[INTERFACE_NAME]]></interface-name>
```

## 📤 Output Formats

### 1. Readable Summary
- Access Point Controller Assignments
- XML Configuration Summary  
- CLI Commands Summary
- Configuration Statistics

### 2. CLI-Only Format
- Clean CLI commands organized by Access Point
- Ready for direct application to network devices
- Comments indicating Access Point names

## 🔧 Scripts Overview

### `simple_config_converter.py` (Recommended)
- **Purpose**: Fast, streamlined processing
- **Best for**: Most use cases, large files
- **Features**: CLI commands + basic XML parsing
- **Output**: Readable summary or CLI-only

### `config_preview_converter.py` (Full-Featured)
- **Purpose**: Comprehensive processing
- **Best for**: Complex configurations, detailed analysis
- **Features**: Full XML/YANG parsing + CLI commands
- **Output**: Detailed summaries with statistics

## 📈 Performance

- **Processing Speed**: ~40K lines in <10 seconds
- **Memory Usage**: Minimal (streaming processing)
- **File Size**: Input 44K lines → Output ~200KB
- **Error Handling**: Graceful handling of malformed data

## 🧪 Testing

Run the test suite:
```bash
python3 -m pytest tests/
```

## 📝 Example Usage

### Input File (config_preview_fairfield.txt)
```
do ap name wttwsd45apnrs01v100a controller primary "frfdca60wcndcrs10" 135.170.23.205
do ap name wttwsd45apnrs01v100a no controller secondary secondary
<policy-name><![CDATA[PT_Color_CLSSC_Floorpla_730b8]]></policy-name>
<vlan-id>730</vlan-id>
```

### Output (Readable Summary)
```
================================================================================
CISCO WIRELESS NETWORK CONFIGURATION PREVIEW
================================================================================
Generated: 2025-09-29 09:51:55

ACCESS POINT CONTROLLER ASSIGNMENTS
--------------------------------------------------

Access Point: wttwsd45apnrs01v100a
  Primary Controller: frfdca60wcndcrs10 (135.170.23.205)
  Secondary Controller: Removed

CONFIGURATION STATISTICS
--------------------------------------------------
Total Access Points: 1040
CLI Commands: 2083
XML Configuration Blocks: 4993
```

### Output (CLI-Only)
```
================================================================================
CISCO WIRELESS CLI COMMANDS
================================================================================
Generated: 2025-09-29 09:57:49

! Access Point: wttwsd45apnrs01v100a
do ap name wttwsd45apnrs01v100a controller primary "frfdca60wcndcrs10" 135.170.23.205
do ap name wttwsd45apnrs01v100a no controller secondary secondary
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📋 Use Cases

- **Network Administrators**: Convert complex configuration previews into readable summaries
- **Automation Engineers**: Extract CLI commands for automated deployment
- **Troubleshooting**: Quickly identify Access Point assignments and configurations
- **Documentation**: Generate human-readable configuration documentation
- **Migration**: Prepare configurations for different network management systems

## 🐛 Troubleshooting

### Common Issues

1. **File Not Found**: Ensure the input file path is correct
2. **Permission Denied**: Check file permissions for reading input and writing output
3. **Memory Issues**: For very large files, use the simple converter
4. **XML Parsing Errors**: These are expected and don't affect CLI command processing

### Performance Tips

- Use `simple_config_converter.py` for faster processing
- Use `--cli-only` mode for CLI command extraction only
- Process files in chunks if memory is limited

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Cisco Systems for network configuration standards
- Python community for excellent standard library
- Network administrators who provided feedback and use cases

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/cisco-config-converter/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/cisco-config-converter/discussions)
- **Documentation**: [Wiki](https://github.com/yourusername/cisco-config-converter/wiki)

---

**Made with ❤️ for the networking community**