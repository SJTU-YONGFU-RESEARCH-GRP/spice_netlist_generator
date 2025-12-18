"""Tests for main CLI module."""

import pytest
from pathlib import Path
from typing import List
from unittest.mock import patch, MagicMock

from spice_netlist_generator.main import (
    parse_device_types,
    ensure_sources_for_ngspice,
    select_random_device_types,
    check_ngspice_available,
    run_ngspice_simulation,
)
from spice_netlist_generator.netlist_generator.generator import DeviceType


class TestParseDeviceTypes:
    """Test device type parsing functionality."""

    def test_parse_single_device_type_short(self) -> None:
        """Test parsing single device type with short form."""
        result = parse_device_types("r")
        assert result == [DeviceType.RESISTOR]

    def test_parse_single_device_type_long(self) -> None:
        """Test parsing single device type with long form."""
        result = parse_device_types("resistor")
        assert result == [DeviceType.RESISTOR]

    def test_parse_multiple_device_types(self) -> None:
        """Test parsing multiple device types."""
        result = parse_device_types("r,c,v")
        expected = [
            DeviceType.RESISTOR,
            DeviceType.CAPACITOR,
            DeviceType.VOLTAGE_SOURCE,
        ]
        assert result == expected

    def test_parse_device_types_with_spaces(self) -> None:
        """Test parsing device types with spaces around commas."""
        result = parse_device_types("r, c, v")
        expected = [
            DeviceType.RESISTOR,
            DeviceType.CAPACITOR,
            DeviceType.VOLTAGE_SOURCE,
        ]
        assert result == expected

    def test_parse_device_types_removes_duplicates(self) -> None:
        """Test that duplicate device types are removed."""
        result = parse_device_types("r,r,c")
        expected = [DeviceType.RESISTOR, DeviceType.CAPACITOR]
        assert result == expected

    def test_parse_invalid_device_type(self) -> None:
        """Test parsing invalid device type raises ValueError."""
        with pytest.raises(ValueError, match="Unknown device type: invalid"):
            parse_device_types("invalid")

    def test_parse_case_insensitive(self) -> None:
        """Test that parsing is case insensitive."""
        result = parse_device_types("R,C,V")
        expected = [
            DeviceType.RESISTOR,
            DeviceType.CAPACITOR,
            DeviceType.VOLTAGE_SOURCE,
        ]
        assert result == expected


class TestEnsureSourcesForNgspice:
    """Test ngspice source requirement functionality."""

    def test_ensure_sources_already_present(self) -> None:
        """Test when sources are already present."""
        device_types = [DeviceType.RESISTOR, DeviceType.VOLTAGE_SOURCE]
        result = ensure_sources_for_ngspice(device_types)
        assert result == device_types

    def test_ensure_sources_voltage_added(self) -> None:
        """Test that voltage source is added when no sources present."""
        device_types = [DeviceType.RESISTOR, DeviceType.CAPACITOR]
        result = ensure_sources_for_ngspice(device_types)
        expected = device_types + [DeviceType.VOLTAGE_SOURCE]
        assert result == expected

    def test_ensure_sources_current_present(self) -> None:
        """Test when current source is present."""
        device_types = [DeviceType.RESISTOR, DeviceType.CURRENT_SOURCE]
        result = ensure_sources_for_ngspice(device_types)
        assert result == device_types


class TestSelectRandomDeviceTypes:
    """Test random device type selection functionality."""

    def test_select_random_device_types_count(self) -> None:
        """Test that correct number of device types are selected."""
        result = select_random_device_types(3, seed=42)
        assert len(result) == 3
        assert all(isinstance(dt, DeviceType) for dt in result)

    def test_select_random_device_types_unique(self) -> None:
        """Test that selected device types are unique."""
        result = select_random_device_types(5, seed=42)
        assert len(set(result)) == 5

    def test_select_random_device_types_reproducible(self) -> None:
        """Test that results are reproducible with same seed."""
        result1 = select_random_device_types(3, seed=42)
        result2 = select_random_device_types(3, seed=42)
        assert result1 == result2

    def test_select_random_device_types_all_types(self) -> None:
        """Test selecting all available device types."""
        all_types = list(DeviceType)
        result = select_random_device_types(len(all_types), seed=42)
        assert len(result) == len(all_types)
        assert set(result) == set(all_types)


class TestCheckNgspiceAvailable:
    """Test ngspice availability checking."""

    @patch("subprocess.run")
    def test_check_ngspice_available_success(self, mock_run: MagicMock) -> None:
        """Test successful ngspice detection."""
        mock_run.return_value.returncode = 0
        assert check_ngspice_available() is True

    @patch("subprocess.run")
    def test_check_ngspice_available_failure(self, mock_run: MagicMock) -> None:
        """Test ngspice not found."""
        mock_run.side_effect = FileNotFoundError
        assert check_ngspice_available() is False

    @patch("subprocess.run")
    def test_check_ngspice_available_timeout(self, mock_run: MagicMock) -> None:
        """Test ngspice timeout."""
        from subprocess import TimeoutExpired

        mock_run.side_effect = TimeoutExpired(cmd=["ngspice"], timeout=5)
        assert check_ngspice_available() is False


class TestRunNgspiceSimulation:
    """Test ngspice simulation execution."""

    @patch("subprocess.Popen")
    def test_run_ngspice_simulation_success(self, mock_popen: MagicMock) -> None:
        """Test successful ngspice simulation."""
        mock_process = MagicMock()
        mock_process.returncode = 0
        mock_process.communicate.return_value = ("simulation output", "")
        mock_popen.return_value = mock_process

        netlist_path = Path("test.cir")
        result = run_ngspice_simulation(netlist_path, "op")

        assert result is True
        mock_popen.assert_called_once()

    @patch("subprocess.Popen")
    def test_run_ngspice_simulation_failure(self, mock_popen: MagicMock) -> None:
        """Test failed ngspice simulation."""
        mock_process = MagicMock()
        mock_process.returncode = 1
        mock_process.communicate.return_value = ("", "error message")
        mock_popen.return_value = mock_process

        netlist_path = Path("test.cir")
        result = run_ngspice_simulation(netlist_path, "op")

        assert result is False

    @patch("subprocess.Popen")
    def test_run_ngspice_simulation_timeout(self, mock_popen: MagicMock) -> None:
        """Test ngspice simulation timeout."""
        from subprocess import TimeoutExpired

        mock_process = MagicMock()
        mock_process.communicate.side_effect = TimeoutExpired(
            cmd=["ngspice"], timeout=30
        )
        mock_popen.return_value = mock_process

        netlist_path = Path("test.cir")
        result = run_ngspice_simulation(netlist_path, "op")

        assert result is False

    @pytest.mark.parametrize(
        "analysis_type,expected_commands",
        [
            ("op", ["op\n", "print all\n", "quit\n"]),
            ("ac", ["ac dec 10 1 1MEG\n", "print vdb(out)\n", "quit\n"]),
            ("tran", ["tran 1u 10m\n", "print v(out)\n", "quit\n"]),
            ("dc", ["dc V1 0 10 0.1\n", "print v(out)\n", "quit\n"]),
            (
                "dc_tran",
                [
                    "dc V1 0 5 0.5\n",
                    "print v(out)\n",
                    "tran 1u 5m\n",
                    "print v(out)\n",
                    "quit\n",
                ],
            ),
        ],
    )
    @patch("subprocess.Popen")
    def test_run_ngspice_simulation_analysis_types(
        self, mock_popen: MagicMock, analysis_type: str, expected_commands: List[str]
    ) -> None:
        """Test different analysis types send correct commands."""
        mock_process = MagicMock()
        mock_process.returncode = 0
        mock_process.communicate.return_value = ("", "")
        mock_popen.return_value = mock_process

        netlist_path = Path("test.cir")
        run_ngspice_simulation(netlist_path, analysis_type)

        # Verify the commands were sent
        args, kwargs = mock_process.communicate.call_args
        commands_sent = args[0]
        expected_command_string = "".join(expected_commands)
        assert commands_sent == expected_command_string
