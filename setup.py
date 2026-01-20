#!/usr/bin/env python3
"""
Setup script for AgentHealth.

AgentHealth - Monitor Team Brain system health, detect stuck agents, 
track efficiency, and prevent failures.

Installation:
    pip install -e .

Usage after installation:
    agenthealth heartbeat FORGE active "Working" "50%"
    agenthealth check-health
    agenthealth stats FORGE
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

setup(
    name="agenthealth",
    version="1.0.0",
    author="Logan Smith",
    author_email="logan@metaphy.dev",
    description="Monitor Team Brain system health - detect stuck agents, track efficiency, prevent failures",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/DonkRonk17/AgentHealth",
    py_modules=["agenthealth"],
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Topic :: System :: Monitoring",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[],  # No dependencies!
    entry_points={
        "console_scripts": [
            "agenthealth=agenthealth:main",
        ],
    },
    keywords="agent monitoring health metrics team-brain ai autonomous",
    project_urls={
        "Bug Reports": "https://github.com/DonkRonk17/AgentHealth/issues",
        "Source": "https://github.com/DonkRonk17/AgentHealth",
        "Documentation": "https://github.com/DonkRonk17/AgentHealth#readme",
    },
)
