#!/usr/bin/env python3
"""
Setup script for Cisco Configuration Converter
"""

from setuptools import setup, find_packages
import os

# Read the README file
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="cisco-config-converter",
    version="1.0.0",
    author="Cisco Configuration Converter Team",
    author_email="your-email@example.com",
    description="Convert Cisco wireless configuration preview files into readable network device configuration text",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/cisco-config-converter",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: System Administrators",
        "Intended Audience :: Telecommunications Industry",
        "Topic :: System :: Networking",
        "Topic :: System :: Systems Administration",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.6",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.6",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=6.0.0",
            "black>=21.0.0",
            "flake8>=3.8.0",
            "mypy>=0.800",
        ],
    },
    entry_points={
        "console_scripts": [
            "cisco-config-convert=scripts.simple_config_converter:main",
            "cisco-config-convert-full=scripts.config_preview_converter:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["examples/*.txt", "tests/*.py"],
    },
    keywords="cisco, network, configuration, converter, wireless, cli, xml, yang",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/cisco-config-converter/issues",
        "Source": "https://github.com/yourusername/cisco-config-converter",
        "Documentation": "https://github.com/yourusername/cisco-config-converter/wiki",
    },
)
