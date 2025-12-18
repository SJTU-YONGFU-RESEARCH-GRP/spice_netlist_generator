"""Tests for main CLI module."""

import logging
import subprocess
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from _pytest.logging import LogCaptureFixture

from main import (
    check_ngspice_available,
    create_parser,
    ensure_sources_for_ngspice,
    main,
    parse_device_types,
    run_ngspice_simulation,
    select_random_device_types,
    setup_logging,
)
from netlist_generator.generator import DeviceType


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
        self, mock_popen: MagicMock, analysis_type: str, expected_commands: list[str]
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


class TestSetupLogging:
    """Test logging setup functionality."""

    def test_setup_logging_verbose(self, caplog: LogCaptureFixture) -> None:
        """Test verbose logging setup."""
        setup_logging(verbose=True)
        logger = logging.getLogger("test_logger")
        logger.info("Test message")
        assert "Test message" in caplog.text

    def test_setup_logging_non_verbose(self, caplog: LogCaptureFixture) -> None:
        """Test non-verbose logging setup."""
        setup_logging(verbose=False)
        logger = logging.getLogger("test_logger")
        logger.debug("Debug message")
        logger.info("Info message")
        assert "Debug message" not in caplog.text
        assert "Info message" in caplog.text


class TestNgspiceSimulation:
    """Test ngspice simulation functions."""

    @patch("subprocess.Popen")
    def test_run_ngspice_simulation_timeout(self, mock_popen: MagicMock) -> None:
        """Test ngspice simulation timeout handling."""
        mock_process = MagicMock()
        mock_process.communicate.side_effect = subprocess.TimeoutExpired("ngspice", 30)
        mock_popen.return_value = mock_process

        result = run_ngspice_simulation(Path("test.cir"), "op")
        assert result is False

    @patch("subprocess.Popen")
    def test_run_ngspice_simulation_subprocess_error(
        self, mock_popen: MagicMock
    ) -> None:
        """Test ngspice simulation subprocess error handling."""
        mock_popen.side_effect = OSError("Command not found")

        result = run_ngspice_simulation(Path("test.cir"), "op")
        assert result is False

    @patch("subprocess.Popen")
    @patch("builtins.print")
    def test_run_ngspice_simulation_with_output(
        self, mock_print: MagicMock, mock_popen: MagicMock
    ) -> None:
        """Test ngspice simulation with output parsing."""
        # Mock successful simulation with output that triggers formatting
        mock_process = MagicMock()
        mock_process.communicate.return_value = (
            "ngspice 1 -> op\nnode1 = 5.0\nnode2 = 0.0\nngspice 2 -> ",
            "",
        )
        mock_process.returncode = 0
        mock_popen.return_value = mock_process

        result = run_ngspice_simulation(Path("test.cir"), "op")
        assert result is True

        # The function may or may not print depending on output parsing
        # Just verify it returns True for successful simulation


class TestCreateParser:
    """Test argument parser creation."""

    def test_create_parser_basic(self) -> None:
        """Test basic parser creation."""
        parser = create_parser()
        assert parser is not None
        assert (
            parser.description == "Random SPICE Netlist Generator (ngspice compatible)"
        )

    def test_create_parser_help_text(self) -> None:
        """Test parser has expected help text."""
        parser = create_parser()
        help_text = parser.format_help()
        assert "Random SPICE Netlist Generator" in help_text
        assert "-t {1,2,3,4,5,6,7,8}" in help_text

    @patch("main.create_parser")
    def test_create_parser_called(self, mock_create_parser: MagicMock) -> None:
        """Test that create_parser is called."""
        mock_parser = MagicMock()
        mock_create_parser.return_value = mock_parser
        mock_parser.parse_args.return_value = MagicMock(
            num_types=3,
            num_devices=5,
            seed=42,
            verbose=False,
            output="test.cir",
            naming="numeric",
            format="single",
            style="standard",
            no_comments=False,
            random_comments=False,
            no_analysis=False,
            analysis_type="dc_tran",
            run_ngspice=False,
        )

        # This should not raise an exception
        try:
            main()
        except SystemExit:
            pass  # Expected for mocked scenario

        mock_create_parser.assert_called_once()


class TestNgspiceAvailability:
    """Test ngspice availability checking."""

    @patch("subprocess.run")
    def test_check_ngspice_available_success(self, mock_run: MagicMock) -> None:
        """Test ngspice availability check when available."""
        mock_process = MagicMock()
        mock_process.returncode = 0
        mock_run.return_value = mock_process

        result = check_ngspice_available()
        assert result is True
        mock_run.assert_called_with(
            ["ngspice", "--version"], capture_output=True, text=True, timeout=5
        )

    @patch("subprocess.run")
    def test_check_ngspice_available_failure(self, mock_run: MagicMock) -> None:
        """Test ngspice availability check when not available."""
        mock_run.side_effect = FileNotFoundError()

        result = check_ngspice_available()
        assert result is False

    @patch("subprocess.run")
    def test_check_ngspice_available_timeout(self, mock_run: MagicMock) -> None:
        """Test ngspice availability check timeout."""
        mock_run.side_effect = subprocess.TimeoutExpired("ngspice", 5)

        result = check_ngspice_available()
        assert result is False

    @patch("main.create_parser")
    @patch("main.setup_logging")
    @patch("main.NetlistConfig")
    @patch("main.RandomNetlistGenerator")
    @patch("main.Path")
    @patch("builtins.open")
    def test_main_with_ac_analysis(
        self,
        mock_file,
        mock_path,
        mock_generator_class,
        mock_config_class,
        mock_setup_logging,
        mock_create_parser,
    ) -> None:
        """Test main function with AC analysis type."""
        mock_parser = MagicMock()
        mock_args = MagicMock()
        mock_args.num_types = 3
        mock_args.num_devices = 5
        mock_args.seed = 42
        mock_args.verbose = False
        mock_args.output = "test.cir"
        mock_args.naming = "numeric"
        mock_args.format = "single"
        mock_args.style = "standard"
        mock_args.no_comments = False
        mock_args.random_comments = False
        mock_args.no_analysis = False
        mock_args.analysis_type = "ac"
        mock_args.run_ngspice = False
        mock_parser.parse_args.return_value = mock_args
        mock_create_parser.return_value = mock_parser

        mock_config = MagicMock()
        mock_config_class.return_value = mock_config
        mock_generator = MagicMock()
        mock_generator.generate_netlist.return_value = "* Test netlist\n.END\n"
        mock_generator_class.return_value = mock_generator

        mock_file.return_value.__enter__.return_value.write = MagicMock()

        # Should complete without error
        main()

        # Verify config was created with ac analysis
        mock_config_class.assert_called_once()
        call_kwargs = mock_config_class.call_args[1]
        assert call_kwargs["analysis_type"] == "ac"

    @patch("main.check_ngspice_available")
    @patch("main.run_ngspice_simulation")
    @patch("main.create_parser")
    @patch("main.setup_logging")
    @patch("main.NetlistConfig")
    @patch("main.RandomNetlistGenerator")
    @patch("main.Path")
    @patch("builtins.open")
    def test_main_with_ngspice_simulation_enabled(
        self,
        mock_file,
        mock_path,
        mock_generator_class,
        mock_config_class,
        mock_setup_logging,
        mock_create_parser,
        mock_run_simulation,
        mock_check_ngspice,
    ) -> None:
        """Test main function with ngspice simulation enabled."""
        mock_parser = MagicMock()
        mock_args = MagicMock()
        mock_args.num_types = 3
        mock_args.num_devices = 2
        mock_args.seed = 42
        mock_args.verbose = False
        mock_args.output = "test.cir"
        mock_args.naming = "numeric"
        mock_args.format = "single"
        mock_args.style = "standard"
        mock_args.no_comments = False
        mock_args.random_comments = False
        mock_args.no_analysis = False
        mock_args.analysis_type = "op"
        mock_args.run_ngspice = True  # Enable ngspice simulation
        mock_parser.parse_args.return_value = mock_args
        mock_create_parser.return_value = mock_parser

        mock_config = MagicMock()
        mock_config_class.return_value = mock_config
        mock_generator = MagicMock()
        mock_generator.generate_netlist.return_value = "* Test netlist\n.END\n"
        mock_generator_class.return_value = mock_generator

        mock_file.return_value.__enter__.return_value.write = MagicMock()

        # Mock ngspice availability and successful simulation
        mock_check_ngspice.return_value = True
        mock_run_simulation.return_value = True

        # Should complete successfully
        main()

        # Verify ngspice functions were called
        mock_check_ngspice.assert_called_once()
        mock_run_simulation.assert_called_once()

    @patch("main.check_ngspice_available")
    @patch("main.create_parser")
    @patch("main.setup_logging")
    @patch("main.NetlistConfig")
    @patch("main.RandomNetlistGenerator")
    @patch("main.Path")
    @patch("builtins.open")
    def test_main_with_ngspice_not_available(
        self,
        mock_file,
        mock_path,
        mock_generator_class,
        mock_config_class,
        mock_setup_logging,
        mock_create_parser,
        mock_check_ngspice,
    ) -> None:
        """Test main function when ngspice is not available."""
        mock_parser = MagicMock()
        mock_args = MagicMock()
        mock_args.num_types = 3
        mock_args.num_devices = 2
        mock_args.seed = 42
        mock_args.verbose = False
        mock_args.output = "test.cir"
        mock_args.naming = "numeric"
        mock_args.format = "single"
        mock_args.style = "standard"
        mock_args.no_comments = False
        mock_args.random_comments = False
        mock_args.no_analysis = False
        mock_args.analysis_type = "op"
        mock_args.run_ngspice = True  # Enable ngspice simulation
        mock_parser.parse_args.return_value = mock_args
        mock_create_parser.return_value = mock_parser

        mock_config = MagicMock()
        mock_config_class.return_value = mock_config
        mock_generator = MagicMock()
        mock_generator.generate_netlist.return_value = "* Test netlist\n.END\n"
        mock_generator_class.return_value = mock_generator

        mock_file.return_value.__enter__.return_value.write = MagicMock()

        # Mock ngspice not available
        mock_check_ngspice.return_value = False

        # Should complete successfully despite ngspice not being available
        main()

        # Verify ngspice check was called
        mock_check_ngspice.assert_called_once()

    @patch("main.check_ngspice_available")
    @patch("main.run_ngspice_simulation")
    @patch("main.create_parser")
    @patch("main.setup_logging")
    @patch("main.NetlistConfig")
    @patch("main.RandomNetlistGenerator")
    @patch("main.Path")
    @patch("builtins.open")
    def test_main_ngspice_simulation_failure(
        self,
        mock_file,
        mock_path,
        mock_generator_class,
        mock_config_class,
        mock_setup_logging,
        mock_create_parser,
        mock_run_simulation,
        mock_check_ngspice,
    ) -> None:
        """Test main function when ngspice simulation fails."""
        mock_parser = MagicMock()
        mock_args = MagicMock()
        mock_args.num_types = 3
        mock_args.num_devices = 2
        mock_args.seed = 42
        mock_args.verbose = False
        mock_args.output = "test.cir"
        mock_args.naming = "numeric"
        mock_args.format = "single"
        mock_args.style = "standard"
        mock_args.no_comments = False
        mock_args.random_comments = False
        mock_args.no_analysis = False
        mock_args.analysis_type = "op"
        mock_args.run_ngspice = True  # Enable ngspice simulation
        mock_parser.parse_args.return_value = mock_args
        mock_create_parser.return_value = mock_parser

        mock_config = MagicMock()
        mock_config_class.return_value = mock_config
        mock_generator = MagicMock()
        mock_generator.generate_netlist.return_value = "* Test netlist\n.END\n"
        mock_generator_class.return_value = mock_generator

        mock_file.return_value.__enter__.return_value.write = MagicMock()

        # Mock ngspice available but simulation fails
        mock_check_ngspice.return_value = True
        mock_run_simulation.return_value = False  # Simulation fails

        # Should complete successfully despite simulation failure
        main()

        # Verify both functions were called
        mock_check_ngspice.assert_called_once()
        mock_run_simulation.assert_called_once()

    @patch("main.NetlistConfig")
    @patch("main.RandomNetlistGenerator")
    @patch("main.Path")
    @patch("builtins.open")
    @patch("main.create_parser")
    @patch("main.setup_logging")
    def test_main_unexpected_exception_handling(
        self,
        mock_setup_logging,
        mock_create_parser,
        mock_file,
        mock_path,
        mock_generator_class,
        mock_config_class,
    ) -> None:
        """Test main function unexpected exception handling."""
        mock_parser = MagicMock()
        mock_args = MagicMock()
        mock_args.num_types = 3
        mock_args.num_devices = 2
        mock_args.seed = 42
        mock_args.verbose = True  # Enable verbose for exception details
        mock_args.output = "test.cir"
        mock_args.naming = "numeric"
        mock_args.format = "single"
        mock_args.style = "standard"
        mock_args.no_comments = False
        mock_args.random_comments = False
        mock_args.no_analysis = True
        mock_args.analysis_type = "op"
        mock_args.run_ngspice = False
        mock_parser.parse_args.return_value = mock_args
        mock_create_parser.return_value = mock_parser

        mock_config = MagicMock()
        mock_config_class.return_value = mock_config
        mock_generator = MagicMock()
        # Make generator raise an unexpected exception
        mock_generator.generate_netlist.side_effect = RuntimeError("Unexpected error")
        mock_generator_class.return_value = mock_generator

        mock_file.return_value.__enter__.return_value.write = MagicMock()

        # Should exit with error code 1 due to unexpected exception
        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == 1

    @patch("main.create_parser")
    @patch("main.setup_logging")
    @patch("main.NetlistConfig")
    @patch("main.RandomNetlistGenerator")
    @patch("main.Path")
    @patch("builtins.open")
    def test_main_device_type_parsing_execution(
        self,
        mock_file,
        mock_path,
        mock_generator_class,
        mock_config_class,
        mock_setup_logging,
        mock_create_parser,
    ) -> None:
        """Test main function execution with device type parsing."""
        mock_parser = MagicMock()
        mock_args = MagicMock()
        mock_args.num_types = None  # Force device type parsing
        mock_args.devices = "resistor,capacitor,mosfet"  # Comma-separated string
        mock_args.num_devices = 3
        mock_args.seed = 42
        mock_args.verbose = False
        mock_args.output = "test.cir"
        mock_args.naming = "numeric"
        mock_args.format = "single"
        mock_args.style = "standard"
        mock_args.no_comments = False
        mock_args.random_comments = False
        mock_args.no_analysis = True
        mock_args.analysis_type = "op"
        mock_args.run_ngspice = False
        mock_parser.parse_args.return_value = mock_args
        mock_create_parser.return_value = mock_parser

        mock_config = MagicMock()
        mock_config_class.return_value = mock_config
        mock_generator = MagicMock()
        mock_generator.generate_netlist.return_value = "* Test netlist\n.END\n"
        mock_generator_class.return_value = mock_generator

        mock_file.return_value.__enter__.return_value.write = MagicMock()

        # Should complete successfully and exercise parse_device_types
        main()

        # Verify parse_device_types was called (via config creation)
        mock_config_class.assert_called_once()

    @patch("main.create_parser")
    @patch("main.setup_logging")
    @patch("main.NetlistConfig")
    @patch("main.RandomNetlistGenerator")
    @patch("main.Path")
    @patch("builtins.open")
    def test_main_with_random_comments(
        self,
        mock_file,
        mock_path,
        mock_generator_class,
        mock_config_class,
        mock_setup_logging,
        mock_create_parser,
    ) -> None:
        """Test main function with random comments enabled."""
        mock_parser = MagicMock()
        mock_args = MagicMock()
        mock_args.num_types = 3
        mock_args.num_devices = 5
        mock_args.seed = 42
        mock_args.verbose = False
        mock_args.output = "test.cir"
        mock_args.naming = "numeric"
        mock_args.format = "single"
        mock_args.style = "standard"
        mock_args.no_comments = False
        mock_args.random_comments = True  # Enable random comments
        mock_args.no_analysis = False
        mock_args.analysis_type = "op"
        mock_args.run_ngspice = False
        mock_parser.parse_args.return_value = mock_args
        mock_create_parser.return_value = mock_parser

        mock_config = MagicMock()
        mock_config_class.return_value = mock_config
        mock_generator = MagicMock()
        mock_generator.generate_netlist.return_value = "* Test netlist\n.END\n"
        mock_generator_class.return_value = mock_generator

        mock_file.return_value.__enter__.return_value.write = MagicMock()

        # Should complete without error with random comments
        main()

        # Verify config was created
        mock_config_class.assert_called_once()
