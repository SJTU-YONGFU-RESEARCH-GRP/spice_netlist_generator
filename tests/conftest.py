"""Pytest configuration and fixtures."""

import pytest
from pathlib import Path
from typing import Generator

from spice_netlist_generator.netlist_generator.generator import (
    NetlistConfig,
    DeviceType,
    RandomNetlistGenerator,
)


@pytest.fixture
def sample_config() -> NetlistConfig:
    """Provide a sample NetlistConfig for testing."""
    return NetlistConfig(
        device_types=[
            DeviceType.RESISTOR,
            DeviceType.CAPACITOR,
            DeviceType.VOLTAGE_SOURCE,
        ],
        num_devices=5,
        seed=42,
    )


@pytest.fixture
def generator(sample_config: NetlistConfig) -> RandomNetlistGenerator:
    """Provide a RandomNetlistGenerator instance for testing."""
    return RandomNetlistGenerator(sample_config)


@pytest.fixture
def temp_netlist_path(tmp_path: Path) -> Path:
    """Provide a temporary path for netlist files."""
    return tmp_path / "test_netlist.cir"


@pytest.fixture
def sample_netlist_content() -> str:
    """Provide sample netlist content for testing."""
    return """* Random SPICE Netlist
* Generated with 3 devices
* Device types: R, C, V
R1 0 1 1k ; R device
C1 1 0 1u ; C device
V1 0 1 DC 5 ; V device
.OP
.END
"""
