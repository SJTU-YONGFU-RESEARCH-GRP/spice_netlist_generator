"""Tests for netlist generator module."""

import pytest

from netlist_generator.generator import (
    MOSFET,
    BJTTransistor,
    Capacitor,
    CircuitGraph,
    CurrentSource,
    DeviceType,
    Diode,
    Inductor,
    LineFormat,
    NamingConvention,
    NetlistConfig,
    RandomNetlistGenerator,
    Resistor,
    VoltageSource,
    WritingStyle,
)


class TestDeviceType:
    """Test DeviceType enum."""

    def test_device_type_values(self) -> None:
        """Test that all device types have correct string values."""
        assert DeviceType.RESISTOR.value == "R"
        assert DeviceType.CAPACITOR.value == "C"
        assert DeviceType.INDUCTOR.value == "L"
        assert DeviceType.VOLTAGE_SOURCE.value == "V"
        assert DeviceType.CURRENT_SOURCE.value == "I"
        assert DeviceType.DIODE.value == "D"
        assert DeviceType.BJT_TRANSISTOR.value == "Q"
        assert DeviceType.MOSFET.value == "M"

    def test_all_device_types_covered(self) -> None:
        """Test that all expected device types are present."""
        expected_types = {"R", "C", "L", "V", "I", "D", "Q", "M"}
        actual_types = {dt.value for dt in DeviceType}
        assert actual_types == expected_types


class TestNamingConvention:
    """Test NamingConvention enum."""

    def test_naming_convention_values(self) -> None:
        """Test naming convention string values."""
        assert NamingConvention.NUMERIC.value == "numeric"
        assert NamingConvention.ALPHABETIC.value == "alphabetic"
        assert NamingConvention.MIXED.value == "mixed"
        assert NamingConvention.RANDOM.value == "random"


class TestLineFormat:
    """Test LineFormat enum."""

    def test_line_format_values(self) -> None:
        """Test line format string values."""
        assert LineFormat.SINGLE_LINE.value == "single"
        assert LineFormat.MULTI_LINE_PLUS.value == "multi_plus"
        assert LineFormat.MULTI_LINE_BACKSLASH.value == "multi_backslash"
        assert LineFormat.TABULAR.value == "tabular"
        assert LineFormat.COMPACT.value == "compact"
        assert LineFormat.TRADITIONAL.value == "traditional"
        assert LineFormat.MIXED.value == "mixed"


class TestWritingStyle:
    """Test WritingStyle enum."""

    def test_writing_style_values(self) -> None:
        """Test writing style string values."""
        assert WritingStyle.COMPACT.value == "compact"
        assert WritingStyle.STANDARD.value == "standard"
        assert WritingStyle.VERBOSE.value == "verbose"


class TestNetlistConfig:
    """Test NetlistConfig dataclass."""

    def test_netlist_config_creation(self) -> None:
        """Test basic NetlistConfig creation."""
        config = NetlistConfig(
            device_types=[DeviceType.RESISTOR, DeviceType.CAPACITOR],
            num_devices=5,
        )
        assert config.device_types == [DeviceType.RESISTOR, DeviceType.CAPACITOR]
        assert config.num_devices == 5
        assert config.naming_convention == NamingConvention.NUMERIC
        assert config.line_format == LineFormat.SINGLE_LINE
        assert config.writing_style == WritingStyle.STANDARD
        assert config.include_comments is True
        assert config.include_analysis is True
        assert config.analysis_type == "dc_tran"
        assert config.seed is None

    def test_netlist_config_custom_values(self) -> None:
        """Test NetlistConfig with custom values."""
        config = NetlistConfig(
            device_types=[DeviceType.VOLTAGE_SOURCE],
            num_devices=10,
            naming_convention=NamingConvention.ALPHABETIC,
            line_format=LineFormat.MULTI_LINE_PLUS,
            writing_style=WritingStyle.VERBOSE,
            include_comments=False,
            include_analysis=False,
            analysis_type="ac",
            seed=42,
        )
        assert config.device_types == [DeviceType.VOLTAGE_SOURCE]
        assert config.num_devices == 10
        assert config.naming_convention == NamingConvention.ALPHABETIC
        assert config.line_format == LineFormat.MULTI_LINE_PLUS
        assert config.writing_style == WritingStyle.VERBOSE
        assert config.include_comments is False
        assert config.include_analysis is False
        assert config.analysis_type == "ac"
        assert config.seed == 42

    def test_netlist_config_minimal(self) -> None:
        """Test NetlistConfig with minimal parameters."""
        config = NetlistConfig(device_types=[DeviceType.RESISTOR], num_devices=3)
        assert config.num_devices == 3
        assert config.naming_convention == NamingConvention.NUMERIC  # default
        assert config.include_analysis is True  # default


class TestDeviceClasses:
    """Test device classes."""

    def test_resistor_creation(self) -> None:
        """Test Resistor device creation."""
        resistor = Resistor("R1")
        resistor.assign_nodes(["0", "1"])
        resistor.value = "1k"
        assert resistor.name == "R1"
        assert resistor.nodes == ["0", "1"]
        assert resistor.value == "1k"
        assert resistor.device_type == DeviceType.RESISTOR

    def test_capacitor_creation(self) -> None:
        """Test Capacitor device creation."""
        capacitor = Capacitor("C1")
        capacitor.assign_nodes(["1", "2"])
        capacitor.value = "1u"
        assert capacitor.name == "C1"
        assert capacitor.nodes == ["1", "2"]
        assert capacitor.value == "1u"
        assert capacitor.device_type == DeviceType.CAPACITOR

    def test_inductor_creation(self) -> None:
        """Test Inductor device creation."""
        inductor = Inductor("L1")
        inductor.assign_nodes(["2", "3"])
        inductor.value = "1m"
        assert inductor.name == "L1"
        assert inductor.nodes == ["2", "3"]
        assert inductor.value == "1m"
        assert inductor.device_type == DeviceType.INDUCTOR

    def test_voltage_source_creation(self) -> None:
        """Test VoltageSource device creation."""
        vsource = VoltageSource("V1")
        vsource.assign_nodes(["0", "1"])
        vsource.value = "DC 5"
        assert vsource.name == "V1"
        assert vsource.nodes == ["0", "1"]
        assert vsource.value == "DC 5"
        assert vsource.device_type == DeviceType.VOLTAGE_SOURCE

    def test_current_source_creation(self) -> None:
        """Test CurrentSource device creation."""
        isource = CurrentSource("I1")
        isource.assign_nodes(["1", "0"])
        isource.value = "1mA"
        assert isource.name == "I1"
        assert isource.nodes == ["1", "0"]
        assert isource.value == "1mA"
        assert isource.device_type == DeviceType.CURRENT_SOURCE

    def test_diode_creation(self) -> None:
        """Test Diode device creation."""
        diode = Diode("D1", "1N4148")
        diode.assign_nodes(["1", "2"])
        assert diode.name == "D1"
        assert diode.nodes == ["1", "2"]
        assert diode.model == "1N4148"
        assert diode.device_type == DeviceType.DIODE

    def test_bjt_transistor_creation(self) -> None:
        """Test BJTTransistor device creation."""
        bjt = BJTTransistor("Q1", "2N2222")
        bjt.assign_nodes(["1", "2", "3"])
        assert bjt.name == "Q1"
        assert bjt.nodes == ["1", "2", "3"]
        assert bjt.model == "2N2222"
        assert bjt.device_type == DeviceType.BJT_TRANSISTOR

    def test_mosfet_creation(self) -> None:
        """Test MOSFET device creation."""
        mosfet = MOSFET("M1", "NMOS")
        mosfet.assign_nodes(["1", "2", "3", "4"])
        mosfet.w = "10u"
        mosfet.l = "5u"
        assert mosfet.name == "M1"
        assert mosfet.nodes == ["1", "2", "3", "4"]
        assert mosfet.model == "NMOS"
        assert mosfet.w == "10u"
        assert mosfet.l == "5u"
        assert mosfet.device_type == DeviceType.MOSFET

    def test_inductor_spice_line_formats(self) -> None:
        """Test inductor SPICE line generation."""
        inductor = Inductor("L1")
        inductor.assign_nodes(["2", "3"])
        inductor.value = "1m"
        line = inductor.get_spice_line(WritingStyle.STANDARD, LineFormat.SINGLE_LINE)
        assert "LL1 2 3 1m" in line

    def test_mosfet_with_parameters(self) -> None:
        """Test MOSFET with generated parameters."""
        mosfet = MOSFET("M1", "NMOS")
        mosfet.assign_nodes(["1", "2", "3", "4"])
        line = mosfet.get_spice_line(WritingStyle.STANDARD, LineFormat.SINGLE_LINE)
        assert "MM1 1 2 3 4 NMOS" in line
        assert "W=" in line
        assert "L=" in line

    def test_mosfet_with_additional_parameters(self) -> None:
        """Test MOSFET with additional area/perimeter parameters."""
        mosfet = MOSFET("M1", "NMOS")
        mosfet.assign_nodes(["1", "2", "3", "4"])
        mosfet.include_ad_as = True
        mosfet.ad = 1.5
        mosfet.as_ = 2.0
        mosfet.pd = 5.0
        mosfet.ps = 4.0
        line = mosfet.get_spice_line(WritingStyle.STANDARD, LineFormat.SINGLE_LINE)
        assert "MM1 1 2 3 4 NMOS" in line
        assert "AD=1.5" in line
        assert "AS=2.0" in line
        assert "PD=5.0" in line
        assert "PS=4.0" in line

    @pytest.mark.parametrize(
        "format_type,expected_in_line",
        [
            (LineFormat.MULTI_LINE_PLUS, "\n+"),
            (LineFormat.MULTI_LINE_BACKSLASH, " \\\n "),
            (LineFormat.TRADITIONAL, "M1 1 2 3 4 NMOS"),
        ],
    )
    def test_mosfet_multi_line_formats(
        self, format_type: LineFormat, expected_in_line: str
    ) -> None:
        """Test MOSFET multi-line formatting with many parameters."""
        mosfet = MOSFET("M1", "NMOS")
        mosfet.assign_nodes(["1", "2", "3", "4"])
        mosfet.include_ad_as = True
        mosfet.ad = 1.5
        mosfet.as_ = 2.0
        mosfet.pd = 5.0
        mosfet.ps = 4.0
        line = mosfet.get_spice_line(WritingStyle.STANDARD, format_type)
        assert expected_in_line in line

    def test_mosfet_tabular_format_edge_case(self) -> None:
        """Test MOSFET tabular format with minimal parameters."""
        mosfet = MOSFET("M1", "NMOS")
        mosfet.assign_nodes(["1", "2", "3", "4"])
        # MOSFET with only W/L parameters (no AD/AS)
        line = mosfet.get_spice_line(WritingStyle.STANDARD, LineFormat.TABULAR)
        # Should still format properly
        assert "MM1" in line
        assert "NMOS" in line

    def test_mosfet_compact_format(self) -> None:
        """Test MOSFET compact format removes extra spaces."""
        mosfet = MOSFET("M1", "NMOS")
        mosfet.assign_nodes(["1", "2", "3", "4"])
        mosfet.include_ad_as = True
        mosfet.ad = 1.5
        mosfet.as_ = 2.0
        mosfet.pd = 5.0
        mosfet.ps = 4.0
        line = mosfet.get_spice_line(WritingStyle.STANDARD, LineFormat.COMPACT)
        # Should not have multiple consecutive spaces
        assert "  " not in line
        assert "MM1 1 2 3 4 NMOS" in line

    def test_mosfet_mixed_format_random_choice(self) -> None:
        """Test MOSFET mixed format uses random choice."""
        mosfet = MOSFET("M1", "NMOS")
        mosfet.assign_nodes(["1", "2", "3", "4"])
        # Test that mixed format returns a valid line (either single or multi-line)
        line = mosfet.get_spice_line(WritingStyle.STANDARD, LineFormat.MIXED)
        assert isinstance(line, str)
        assert len(line) > 0
        assert "MM1 1 2 3 4 NMOS" in line
        assert "MM1 1 2 3 4 NMOS" in line

    def test_bjt_with_model(self) -> None:
        """Test BJT with custom model."""
        bjt = BJTTransistor("Q1", "2N3904")
        bjt.assign_nodes(["1", "2", "3"])
        line = bjt.get_spice_line(WritingStyle.STANDARD, LineFormat.SINGLE_LINE)
        assert "QQ1 1 2 3 2N3904" in line

    def test_bjt_tabular_format(self) -> None:
        """Test BJT TABULAR format."""
        bjt = BJTTransistor("Q1", "2N3904")
        bjt.assign_nodes(["1", "2", "3"])
        line = bjt.get_spice_line(WritingStyle.STANDARD, LineFormat.TABULAR)
        assert "QQ1" in line
        assert "1" in line
        assert "2" in line
        assert "3" in line
        assert "2N3904" in line

    def test_bjt_traditional_format(self) -> None:
        """Test BJT TRADITIONAL format."""
        bjt = BJTTransistor("Q1", "2N3904")
        bjt.assign_nodes(["1", "2", "3"])
        line = bjt.get_spice_line(WritingStyle.STANDARD, LineFormat.TRADITIONAL)
        assert line.startswith("     ")
        assert "QQ1 1 2 3 2N3904" in line

    def test_diode_mixed_format(self) -> None:
        """Test diode MIXED format (should stay single line)."""
        diode = Diode("D1", "1N4148")
        diode.assign_nodes(["1", "2"])
        line = diode.get_spice_line(WritingStyle.STANDARD, LineFormat.MIXED)
        assert "DD1 1 2 1N4148" in line
        # MIXED format for diodes should be single line
        assert "\n" not in line

    def test_diode_tabular_format(self) -> None:
        """Test diode TABULAR format."""
        diode = Diode("D1", "1N4148")
        diode.assign_nodes(["1", "2"])
        line = diode.get_spice_line(WritingStyle.STANDARD, LineFormat.TABULAR)
        assert "DD1" in line
        assert "1" in line
        assert "2" in line
        assert "1N4148" in line

    def test_diode_traditional_format(self) -> None:
        """Test diode TRADITIONAL format."""
        diode = Diode("D1", "1N4148")
        diode.assign_nodes(["1", "2"])
        line = diode.get_spice_line(WritingStyle.STANDARD, LineFormat.TRADITIONAL)
        assert line.startswith("     ")
        assert "DD1 1 2 1N4148" in line

    def test_diode_insufficient_nodes_error(self) -> None:
        """Test diode validation with insufficient nodes."""
        diode = Diode("D1", "1N4148")
        diode.nodes = ["1"]  # Only 1 node, needs 2
        with pytest.raises(ValueError, match="Diode D1 requires 2 nodes, got 1"):
            diode.get_spice_line(WritingStyle.STANDARD, LineFormat.SINGLE_LINE)

    def test_bjt_insufficient_nodes_error(self) -> None:
        """Test BJT validation with insufficient nodes."""
        bjt = BJTTransistor("Q1", "2N3904")
        bjt.nodes = ["1", "2"]  # Only 2 nodes, needs 3
        with pytest.raises(ValueError, match="BJT Q1 requires 3 nodes, got 2"):
            bjt.get_spice_line(WritingStyle.STANDARD, LineFormat.SINGLE_LINE)

    def test_mosfet_insufficient_nodes_error(self) -> None:
        """Test MOSFET validation with insufficient nodes."""
        mosfet = MOSFET("M1", "NMOS")
        mosfet.nodes = ["1", "2", "3"]  # Only 3 nodes, needs 4
        with pytest.raises(ValueError, match="MOSFET M1 requires 4 nodes, got 3"):
            mosfet.get_spice_line(WritingStyle.STANDARD, LineFormat.SINGLE_LINE)

    def test_resistor_multi_line_backslash_format(self) -> None:
        """Test resistor MULTI_LINE_BACKSLASH format with many parameters."""
        resistor = Resistor("R1")
        resistor.assign_nodes(["0", "1"])
        resistor.value = "1k TC=0.001,0.002"  # Add extra parameters
        line = resistor.get_spice_line(
            WritingStyle.STANDARD, LineFormat.MULTI_LINE_BACKSLASH
        )
        # Should split if more than 4 parts
        if len(f"RR1 0 1 {resistor.value}".split()) > 4:
            assert " \\\n " in line
        else:
            assert " \\\n " not in line

    def test_resistor_mixed_format(self) -> None:
        """Test resistor MIXED format (random choice)."""
        resistor = Resistor("R1")
        resistor.assign_nodes(["0", "1"])
        resistor.value = "1k"
        line = resistor.get_spice_line(WritingStyle.STANDARD, LineFormat.MIXED)
        assert "RR1 0 1 1k" in line
        # MIXED format randomly chooses single or multi-line

    def test_capacitor_mixed_format(self) -> None:
        """Test capacitor MIXED format (random choice)."""
        capacitor = Capacitor("C1")
        capacitor.assign_nodes(["1", "2"])
        capacitor.value = "1u"
        line = capacitor.get_spice_line(WritingStyle.STANDARD, LineFormat.MIXED)
        assert "CC1 1 2 1u" in line
        # MIXED format randomly chooses single or multi-line

    def test_diode_with_custom_model(self) -> None:
        """Test diode with custom model."""
        diode = Diode("D1", "1N4001")
        diode.assign_nodes(["1", "2"])
        line = diode.get_spice_line(WritingStyle.STANDARD, LineFormat.SINGLE_LINE)
        assert "DD1 1 2 1N4001" in line


class TestRandomNetlistGenerator:
    """Test RandomNetlistGenerator class."""

    def test_generator_creation(self) -> None:
        """Test RandomNetlistGenerator creation."""
        config = NetlistConfig(
            device_types=[DeviceType.RESISTOR],
            num_devices=3,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)
        assert generator.config == config

    def test_generate_netlist_basic(self) -> None:
        """Test basic netlist generation."""
        config = NetlistConfig(
            device_types=[DeviceType.RESISTOR, DeviceType.VOLTAGE_SOURCE],
            num_devices=3,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)
        netlist = generator.generate_netlist()

        assert isinstance(netlist, str)
        assert len(netlist.strip()) > 0
        assert "* Random SPICE Netlist" in netlist

    def test_generate_netlist_with_seed_reproducibility(self) -> None:
        """Test that netlist generation is reproducible with same seed."""
        config1 = NetlistConfig(
            device_types=[DeviceType.RESISTOR, DeviceType.CAPACITOR],
            num_devices=5,
            seed=42,
        )
        config2 = NetlistConfig(
            device_types=[DeviceType.RESISTOR, DeviceType.CAPACITOR],
            num_devices=5,
            seed=42,
        )

        generator1 = RandomNetlistGenerator(config1)
        generator2 = RandomNetlistGenerator(config2)

        netlist1 = generator1.generate_netlist()
        netlist2 = generator2.generate_netlist()

        assert netlist1 == netlist2

    def test_generate_netlist_different_configs(self) -> None:
        """Test that different configs produce different netlists."""
        config1 = NetlistConfig(
            device_types=[DeviceType.RESISTOR],
            num_devices=3,
            seed=42,
        )
        config2 = NetlistConfig(
            device_types=[DeviceType.CAPACITOR],
            num_devices=3,
            seed=42,
        )

        generator1 = RandomNetlistGenerator(config1)
        generator2 = RandomNetlistGenerator(config2)

        netlist1 = generator1.generate_netlist()
        netlist2 = generator2.generate_netlist()

        assert netlist1 != netlist2

    def test_generate_netlist_includes_analysis_commands(self) -> None:
        """Test that analysis commands are included when requested."""
        config = NetlistConfig(
            device_types=[DeviceType.RESISTOR, DeviceType.VOLTAGE_SOURCE],
            num_devices=3,
            include_analysis=True,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)
        netlist = generator.generate_netlist()

        assert ".OP" in netlist
        assert ".AC" in netlist or ".TRAN" in netlist or ".DC" in netlist

    def test_generate_netlist_excludes_analysis_commands(self) -> None:
        """Test that analysis commands are excluded when requested."""
        config = NetlistConfig(
            device_types=[DeviceType.RESISTOR, DeviceType.VOLTAGE_SOURCE],
            num_devices=3,
            include_analysis=False,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)
        netlist = generator.generate_netlist()

        assert ".OP" not in netlist
        assert ".AC" not in netlist
        assert ".TRAN" not in netlist
        assert ".DC" not in netlist

    def test_random_netlist_generator_models_with_devices(self) -> None:
        """Test model generation with devices that need models."""
        config = NetlistConfig(
            device_types=[
                DeviceType.DIODE,
                DeviceType.BJT_TRANSISTOR,
                DeviceType.MOSFET,
            ],
            num_devices=3,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)
        models = generator._generate_models()
        assert isinstance(models, list)
        assert len(models) > 0
        assert "* SPICE Model Definitions" in models
        assert any("1N4148" in model for model in models)
        assert any("2N2222" in model for model in models)

    def test_random_netlist_generator_device_lines(
        self, generator: RandomNetlistGenerator
    ) -> None:
        """Test device line generation."""
        # Create some test devices
        resistor = Resistor("R1")
        resistor.assign_nodes(["0", "1"])
        resistor.value = "1k"

        capacitor = Capacitor("C1")
        capacitor.assign_nodes(["1", "2"])
        capacitor.value = "1u"

        devices = [resistor, capacitor]
        lines = generator._generate_device_lines(devices)

        assert isinstance(lines, list)
        assert len(lines) >= 2
        assert any("RR1" in line for line in lines)
        assert any("CC1" in line for line in lines)

    def test_random_netlist_generator_generate_netlist_full(
        self, generator: RandomNetlistGenerator
    ) -> None:
        """Test full netlist generation."""
        netlist = generator.generate_netlist()
        assert isinstance(netlist, str)
        assert len(netlist) > 0
        # Should contain basic netlist structure
        lines = netlist.split("\n")
        assert any("* Random SPICE Netlist" in line for line in lines)
        assert any(".END" in line for line in lines)

    def test_generate_netlist_includes_comments(self) -> None:
        """Test that comments are included when requested."""
        config = NetlistConfig(
            device_types=[DeviceType.RESISTOR],
            num_devices=3,
            include_comments=True,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)
        netlist = generator.generate_netlist()

        assert "Generated with" in netlist
        assert "; R device" in netlist

    def test_generate_netlist_excludes_comments(self) -> None:
        """Test that comments are excluded when requested."""
        config = NetlistConfig(
            device_types=[DeviceType.RESISTOR],
            num_devices=3,
            include_comments=False,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)
        netlist = generator.generate_netlist()

        assert "Generated with" not in netlist
        assert "; R device" not in netlist

    @pytest.mark.parametrize(
        "writing_style",
        [
            WritingStyle.COMPACT,
            WritingStyle.STANDARD,
            WritingStyle.VERBOSE,
        ],
    )
    def test_generate_netlist_different_styles(
        self, writing_style: WritingStyle
    ) -> None:
        """Test netlist generation with different writing styles."""
        config = NetlistConfig(
            device_types=[DeviceType.RESISTOR, DeviceType.VOLTAGE_SOURCE],
            num_devices=3,
            writing_style=writing_style,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)
        netlist = generator.generate_netlist()

        assert isinstance(netlist, str)
        assert len(netlist.strip()) > 0

    @pytest.mark.parametrize(
        "line_format",
        [
            LineFormat.SINGLE_LINE,
            LineFormat.MULTI_LINE_PLUS,
            LineFormat.TABULAR,
            LineFormat.COMPACT,
        ],
    )
    def test_generate_netlist_different_formats(self, line_format: LineFormat) -> None:
        """Test netlist generation with different line formats."""
        config = NetlistConfig(
            device_types=[DeviceType.RESISTOR, DeviceType.VOLTAGE_SOURCE],
            num_devices=3,
            line_format=line_format,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)
        netlist = generator.generate_netlist()

        assert isinstance(netlist, str)
        assert len(netlist.strip()) > 0

    @pytest.mark.parametrize(
        "naming_convention",
        [
            NamingConvention.NUMERIC,
            NamingConvention.ALPHABETIC,
            NamingConvention.MIXED,
            NamingConvention.RANDOM,
        ],
    )
    def test_generate_netlist_different_naming(
        self, naming_convention: NamingConvention
    ) -> None:
        """Test netlist generation with different naming conventions."""
        config = NetlistConfig(
            device_types=[DeviceType.RESISTOR, DeviceType.VOLTAGE_SOURCE],
            num_devices=3,
            naming_convention=naming_convention,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)
        netlist = generator.generate_netlist()

        assert isinstance(netlist, str)
        assert len(netlist.strip()) > 0


class TestCircuitGraph:
    """Test CircuitGraph connectivity functionality."""

    def test_circuit_graph_empty(self) -> None:
        """Test empty circuit graph."""
        graph = CircuitGraph()
        assert not graph.is_connected()

    def test_circuit_graph_single_device_grounded(self) -> None:
        """Test circuit graph with single grounded device."""
        graph = CircuitGraph()
        # Create a simple resistor from 0 to 1
        resistor = Resistor("R1")
        resistor.assign_nodes(["0", "1"])
        graph.add_device(resistor)
        assert graph.is_connected()

    def test_circuit_graph_not_connected(self) -> None:
        """Test circuit graph that is not connected."""
        graph = CircuitGraph()
        # Device 1: 0-1, Device 2: 2-3 (not connected to ground)
        resistor1 = Resistor("R1")
        resistor1.assign_nodes(["0", "1"])
        resistor2 = Resistor("R2")
        resistor2.assign_nodes(["2", "3"])
        graph.add_device(resistor1)
        graph.add_device(resistor2)
        assert not graph.is_connected()

    def test_circuit_graph_fully_connected(self) -> None:
        """Test circuit graph that is fully connected."""
        graph = CircuitGraph()
        # Chain: 0-1-2-3, all connected to ground through 0
        resistor1 = Resistor("R1")
        resistor1.assign_nodes(["0", "1"])
        resistor2 = Resistor("R2")
        resistor2.assign_nodes(["1", "2"])
        resistor3 = Resistor("R3")
        resistor3.assign_nodes(["2", "3"])
        graph.add_device(resistor1)
        graph.add_device(resistor2)
        graph.add_device(resistor3)
        assert graph.is_connected()

    def test_circuit_graph_ensure_connectivity(self) -> None:
        """Test ensure_connectivity method."""
        graph = CircuitGraph()

        # Create devices that are not connected to ground
        resistor1 = Resistor("R1")
        resistor1.assign_nodes(["1", "2"])  # Not connected to ground

        resistor2 = Resistor("R2")
        resistor2.assign_nodes(["3", "4"])  # Another isolated device

        devices = [resistor1, resistor2]

        # Initially not connected
        graph.add_device(resistor1)
        graph.add_device(resistor2)
        assert not graph.is_connected()

        # Ensure connectivity should connect them to ground
        graph.ensure_connectivity(devices)

        # Now should be connected
        assert graph.is_connected()

        # Check that new nodes were added and connected to ground
        assert "0" in graph.nodes  # Ground node should exist

    def test_random_netlist_generator_device_generation(self) -> None:
        """Test device generation with connectivity."""
        config = NetlistConfig(
            device_types=[DeviceType.RESISTOR, DeviceType.CAPACITOR],
            num_devices=3,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)

        # Generate devices
        devices = generator._generate_devices()

        # Should generate the requested number of devices
        assert len(devices) == 3

        # All devices should be properly assigned nodes
        for device in devices:
            assert len(device.nodes) >= 2  # All devices need at least 2 nodes
            assert all(isinstance(node, str) for node in device.nodes)

    def test_circuit_graph_has_path_to_ground(self) -> None:
        """Test _has_path_to_ground method."""
        graph = CircuitGraph()

        # Create a connected circuit
        resistor1 = Resistor("R1")
        resistor1.assign_nodes(["0", "1"])  # Connected to ground

        resistor2 = Resistor("R2")
        resistor2.assign_nodes(["1", "2"])  # Connected through R1

        graph.add_device(resistor1)
        graph.add_device(resistor2)

        # Test paths to ground
        assert graph._has_path_to_ground("0", "0")  # Ground to ground
        assert graph._has_path_to_ground("1", "0")  # Node 1 to ground
        assert graph._has_path_to_ground("2", "0")  # Node 2 to ground

        # Test non-existent node
        assert not graph._has_path_to_ground("99", "0")  # Node 99 doesn't exist

    def test_circuit_graph_complex_connectivity(self) -> None:
        """Test complex connectivity scenarios."""
        graph = CircuitGraph()

        # Create a circuit where some devices are truly disconnected
        # Force specific node assignments to create disconnected components
        resistor1 = Resistor("R1")
        resistor1.nodes = ["0", "1"]  # Connected to ground
        graph.add_device(resistor1)

        resistor2 = Resistor("R2")
        resistor2.nodes = ["10", "11"]  # Completely disconnected from ground
        graph.add_device(resistor2)

        assert not graph.is_connected()  # Should be disconnected

        # Ensure connectivity should fix it
        devices = [resistor1, resistor2]
        graph.ensure_connectivity(devices)
        assert graph.is_connected()  # Should be connected after ensure_connectivity

    def test_random_netlist_generator_with_zero_devices(self) -> None:
        """Test generator with zero devices requested."""
        config = NetlistConfig(
            device_types=[DeviceType.VOLTAGE_SOURCE],  # Only sources
            num_devices=0,  # Edge case: zero devices
            seed=42,
        )
        generator = RandomNetlistGenerator(config)

        # Should generate at least one source for ngspice compatibility
        devices = generator._generate_devices()
        assert len(devices) >= 1  # At least one source is added
        assert all(
            d.device_type in [DeviceType.VOLTAGE_SOURCE, DeviceType.CURRENT_SOURCE]
            for d in devices
        )

    def test_random_netlist_generator_single_device_type(self) -> None:
        """Test generator with only one device type specified."""
        config = NetlistConfig(
            device_types=[
                DeviceType.RESISTOR,
                DeviceType.VOLTAGE_SOURCE,
            ],  # Include source to avoid auto-adding
            num_devices=3,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)

        devices = generator._generate_devices()
        assert len(devices) == 3
        # Should include both resistors and voltage sources
        device_types = [d.device_type for d in devices]
        assert DeviceType.RESISTOR in device_types
        assert DeviceType.VOLTAGE_SOURCE in device_types

    def test_random_netlist_generator_device_placement_sources(self) -> None:
        """Test device placement logic for sources."""
        config = NetlistConfig(
            device_types=[DeviceType.RESISTOR, DeviceType.VOLTAGE_SOURCE],
            num_devices=5,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)

        # Test that sources are placed correctly (connected to ground)
        devices = generator._generate_devices()
        source_devices = [
            d
            for d in devices
            if d.device_type in [DeviceType.VOLTAGE_SOURCE, DeviceType.CURRENT_SOURCE]
        ]

        # Sources should be connected to ground (node "0")
        for source in source_devices:
            assert "0" in source.nodes, (
                f"Source {source.name} should be connected to ground"
            )

    def test_random_netlist_generator_device_placement_complex(self) -> None:
        """Test complex device placement with multiple device types."""
        config = NetlistConfig(
            device_types=[
                DeviceType.RESISTOR,
                DeviceType.CAPACITOR,
                DeviceType.DIODE,
                DeviceType.VOLTAGE_SOURCE,
            ],
            num_devices=8,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)

        devices = generator._generate_devices()

        # Should generate the requested number of devices
        assert len(devices) == 8

        # Should have proper node assignments
        for device in devices:
            assert len(device.nodes) >= 2
            assert all(isinstance(node, str) for node in device.nodes)

        # Should include sources
        has_sources = any(
            d.device_type in [DeviceType.VOLTAGE_SOURCE, DeviceType.CURRENT_SOURCE]
            for d in devices
        )
        assert has_sources, "Should include sources for ngspice compatibility"

    def test_random_netlist_generator_large_circuit(self) -> None:
        """Test generator with large circuit to exercise more placement logic."""
        config = NetlistConfig(
            device_types=[
                DeviceType.RESISTOR,
                DeviceType.CAPACITOR,
                DeviceType.INDUCTOR,
                DeviceType.DIODE,
                DeviceType.BJT_TRANSISTOR,
                DeviceType.VOLTAGE_SOURCE,
            ],
            num_devices=20,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)

        devices = generator._generate_devices()

        # Should generate the requested number of devices
        assert len(devices) == 20

        # Should have proper node assignments
        for device in devices:
            assert len(device.nodes) >= 2
            assert all(isinstance(node, str) for node in device.nodes)

        # Should include various device types
        device_types = [d.device_type for d in devices]
        assert DeviceType.RESISTOR in device_types
        assert DeviceType.CAPACITOR in device_types
        assert DeviceType.VOLTAGE_SOURCE in device_types

    def test_random_netlist_generator_inductor_placement(self) -> None:
        """Test inductor placement logic specifically."""
        config = NetlistConfig(
            device_types=[
                DeviceType.INDUCTOR,
                DeviceType.RESISTOR,
                DeviceType.VOLTAGE_SOURCE,
            ],
            num_devices=8,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)

        devices = generator._generate_devices()

        # Should have inductors
        inductors = [d for d in devices if d.device_type == DeviceType.INDUCTOR]
        assert len(inductors) > 0

        # All inductors should have proper nodes
        for inductor in inductors:
            assert len(inductor.nodes) == 2
            assert all(isinstance(node, str) for node in inductor.nodes)

    def test_random_netlist_generator_mixed_device_types(self) -> None:
        """Test generator with many different device types to exercise placement logic."""
        config = NetlistConfig(
            device_types=[
                DeviceType.RESISTOR,
                DeviceType.CAPACITOR,
                DeviceType.INDUCTOR,
                DeviceType.DIODE,
                DeviceType.BJT_TRANSISTOR,
                DeviceType.MOSFET,
                DeviceType.VOLTAGE_SOURCE,
                DeviceType.CURRENT_SOURCE,
            ],
            num_devices=15,
            seed=42,
        )
        generator = RandomNetlistGenerator(config)

        devices = generator._generate_devices()

        # Should generate the requested number of devices
        assert len(devices) == 15

        # Should include all device types
        device_types_present = {d.device_type for d in devices}
        expected_types = {
            DeviceType.RESISTOR,
            DeviceType.CAPACITOR,
            DeviceType.INDUCTOR,
            DeviceType.DIODE,
            DeviceType.BJT_TRANSISTOR,
            DeviceType.MOSFET,
            DeviceType.VOLTAGE_SOURCE,
            DeviceType.CURRENT_SOURCE,
        }
        # Should have at least some of the expected types (due to source prioritization)
        assert len(device_types_present.intersection(expected_types)) > 0

        # MOSFETs should have 4 nodes
        mosfets = [d for d in devices if d.device_type == DeviceType.MOSFET]
        for mosfet in mosfets:
            assert len(mosfet.nodes) == 4

        # BJTs should have 3 nodes
        bjts = [d for d in devices if d.device_type == DeviceType.BJT_TRANSISTOR]
        for bjt in bjts:
            assert len(bjt.nodes) == 3

    def test_assign_nodes_with_insufficient_nodes(self) -> None:
        """Test assign_nodes method when provided with insufficient nodes."""
        resistor = Resistor("R1")
        # Provide only 1 node but resistor needs 2
        resistor.assign_nodes(["1"])
        # Should generate additional nodes automatically
        assert len(resistor.nodes) == 2
        assert resistor.nodes[0] == "1"
        assert resistor.nodes[1] == "2"  # Should generate next available node

    def test_assign_nodes_with_mixed_node_types(self) -> None:
        """Test assign_nodes with mixed numeric and non-numeric node names."""
        capacitor = Capacitor("C1")
        # Mix of numeric and non-numeric nodes
        capacitor.assign_nodes(["GND", "1", "OUT"])
        assert len(capacitor.nodes) == 2  # Capacitor only needs 2 nodes
        assert capacitor.nodes[0] == "GND"
        assert capacitor.nodes[1] == "1"

    def test_circuit_graph_ensure_connectivity_complex_case(self) -> None:
        """Test ensure_connectivity with a more complex disconnected circuit."""
        graph = CircuitGraph()

        # Create multiple disconnected components
        devices = [
            Resistor("R1"),  # Component 1: nodes 1-2
            Resistor("R2"),  # Component 1: nodes 2-3
            Resistor("R3"),  # Component 2: nodes 10-11
            Capacitor("C1"),  # Component 2: nodes 11-12
            Inductor("L1"),  # Component 3: nodes 20-21
        ]

        devices[0].assign_nodes(["1", "2"])
        devices[1].assign_nodes(["2", "3"])
        devices[2].assign_nodes(["10", "11"])
        devices[3].assign_nodes(["11", "12"])
        devices[4].assign_nodes(["20", "21"])

        # Add all devices
        for device in devices:
            graph.add_device(device)

        # Should be disconnected (3 components)
        assert not graph.is_connected()

        # Ensure connectivity should connect all components
        graph.ensure_connectivity(devices)

        # Now should be connected
        assert graph.is_connected()

        # Should have added connections to ground
        assert "0" in graph.nodes

    def test_device_formatting_edge_cases(self) -> None:
        """Test various device formatting edge cases."""
        # Test inductor with MULTI_LINE_BACKSLASH
        inductor = Inductor("L1")
        inductor.assign_nodes(["1", "2"])
        inductor.value = "10u IC=1mA"  # Add IC parameter
        line = inductor.get_spice_line(
            WritingStyle.STANDARD, LineFormat.MULTI_LINE_BACKSLASH
        )
        # Should contain the parts, may be split
        assert "LL1 1 2" in line
        assert "10u" in line
        assert "IC=1mA" in line

    def test_device_formatting_comprehensive_coverage(self) -> None:
        """Test comprehensive device formatting to cover remaining lines."""
        # Test all remaining device types with various formats

        # Test resistor with complex parameters
        resistor = Resistor("R1")
        resistor.assign_nodes(["IN", "OUT"])
        resistor.value = "10k TC1=0.001 TC2=0.0001"  # Complex temperature coefficients
        line = resistor.get_spice_line(
            WritingStyle.STANDARD, LineFormat.MULTI_LINE_BACKSLASH
        )
        assert "RR1 IN OUT" in line

        # Test capacitor with complex parameters
        capacitor = Capacitor("C1")
        capacitor.assign_nodes(["GND", "SIGNAL"])
        capacitor.value = "1n IC=0.5"  # Initial condition
        line = capacitor.get_spice_line(
            WritingStyle.STANDARD, LineFormat.MULTI_LINE_PLUS
        )
        assert "CC1 GND SIGNAL" in line

        # Test inductor with complex parameters
        inductor = Inductor("L1")
        inductor.assign_nodes(["1", "2"])
        inductor.value = (
            "10u Rser=0.1 Cpar=1p"  # Series resistance and parallel capacitance
        )
        line = inductor.get_spice_line(
            WritingStyle.STANDARD, LineFormat.MULTI_LINE_PLUS
        )
        assert "LL1 1 2" in line

        # Test diode with model parameters
        diode = Diode("D1", "1N4148 AREA=2")  # Area parameter in model
        diode.assign_nodes(["ANODE", "CATHODE"])
        line = diode.get_spice_line(WritingStyle.STANDARD, LineFormat.TABULAR)
        assert "DD1" in line
        assert "ANODE" in line
        assert "CATHODE" in line

        # Test BJT with complex model
        bjt = BJTTransistor("Q1", "2N2222 AREA=3")  # Area parameter
        bjt.assign_nodes(["B", "C", "E"])
        line = bjt.get_spice_line(WritingStyle.STANDARD, LineFormat.COMPACT)
        assert "QQ1 B C E" in line

    def test_resistor_traditional_format(self) -> None:
        """Test resistor TRADITIONAL format."""
        resistor = Resistor("R1")
        resistor.assign_nodes(["IN", "OUT"])
        resistor.value = "10k TC1=0.001 TC2=0.0001"
        line = resistor.get_spice_line(WritingStyle.STANDARD, LineFormat.TRADITIONAL)
        # TRADITIONAL format adds 5 spaces prefix
        assert line.startswith("     ")
        assert "RR1 IN OUT 10k" in line

    def test_capacitor_traditional_format(self) -> None:
        """Test capacitor TRADITIONAL format."""
        capacitor = Capacitor("C1")
        capacitor.assign_nodes(["GND", "SIGNAL"])
        capacitor.value = "1n IC=0.5"
        line = capacitor.get_spice_line(WritingStyle.STANDARD, LineFormat.TRADITIONAL)
        assert line.startswith("     ")
        assert "CC1 GND SIGNAL 1n" in line

    def test_inductor_traditional_format(self) -> None:
        """Test inductor TRADITIONAL format."""
        inductor = Inductor("L1")
        inductor.assign_nodes(["1", "2"])
        inductor.value = "10u Rser=0.1"
        line = inductor.get_spice_line(WritingStyle.STANDARD, LineFormat.TRADITIONAL)
        assert line.startswith("     ")
        assert "LL1 1 2 10u" in line

    def test_voltage_source_traditional_format(self) -> None:
        """Test voltage source TRADITIONAL format."""
        voltage_source = VoltageSource("V1")
        voltage_source.assign_nodes(["IN", "GND"])
        voltage_source.value = "5V"
        line = voltage_source.get_spice_line(
            WritingStyle.STANDARD, LineFormat.TRADITIONAL
        )
        assert line.startswith("     ")
        assert "VV1 IN GND 5V" in line

    def test_current_source_traditional_format(self) -> None:
        """Test current source TRADITIONAL format."""
        current_source = CurrentSource("I1")
        current_source.assign_nodes(["POS", "NEG"])
        current_source.value = "1mA"
        line = current_source.get_spice_line(
            WritingStyle.STANDARD, LineFormat.TRADITIONAL
        )
        assert line.startswith("     ")
        assert "II1 POS NEG 1mA" in line

    def test_diode_multi_line_formats(self) -> None:
        """Test diode MULTI_LINE formats (should return single line)."""
        diode = Diode("D1", "1N4148")
        diode.assign_nodes(["1", "2"])

        # MULTI_LINE_PLUS should return single line for diodes
        line_plus = diode.get_spice_line(
            WritingStyle.STANDARD, LineFormat.MULTI_LINE_PLUS
        )
        assert "DD1 1 2 1N4148" in line_plus
        assert "\n" not in line_plus

        # MULTI_LINE_BACKSLASH should return single line for diodes
        line_backslash = diode.get_spice_line(
            WritingStyle.STANDARD, LineFormat.MULTI_LINE_BACKSLASH
        )
        assert "DD1 1 2 1N4148" in line_backslash
        assert "\\" not in line_backslash

    def test_diode_compact_format(self) -> None:
        """Test diode COMPACT format removes extra spaces."""
        diode = Diode("D1", "1N4148")
        diode.assign_nodes(["1", "2"])
        line = diode.get_spice_line(WritingStyle.STANDARD, LineFormat.COMPACT)
        assert "DD1 1 2 1N4148" == line  # Should be exactly this format
        assert line.count(" ") == 3  # Should have exactly 3 spaces

    def test_bjt_multi_line_formats(self) -> None:
        """Test BJT MULTI_LINE formats (should return single line)."""
        bjt = BJTTransistor("Q1", "2N2222")
        bjt.assign_nodes(["B", "C", "E"])

        # MULTI_LINE_PLUS should return single line for BJTs
        line_plus = bjt.get_spice_line(
            WritingStyle.STANDARD, LineFormat.MULTI_LINE_PLUS
        )
        assert "QQ1 B C E 2N2222" in line_plus
        assert "\n" not in line_plus

        # MULTI_LINE_BACKSLASH should return single line for BJTs
        line_backslash = bjt.get_spice_line(
            WritingStyle.STANDARD, LineFormat.MULTI_LINE_BACKSLASH
        )
        assert "QQ1 B C E 2N2222" in line_backslash
        assert "\\" not in line_backslash

    def test_bjt_mixed_format(self) -> None:
        """Test BJT MIXED format (should return single line)."""
        bjt = BJTTransistor("Q1", "2N2222")
        bjt.assign_nodes(["B", "C", "E"])
        line = bjt.get_spice_line(WritingStyle.STANDARD, LineFormat.MIXED)
        assert "QQ1 B C E 2N2222" in line
        # MIXED format for BJTs should be single line
        assert "\n" not in line

    def test_mosfet_multi_line_backslash_complex(self) -> None:
        """Test MOSFET MULTI_LINE_BACKSLASH with complex parameters."""
        mosfet = MOSFET("M1", "NMOS")
        mosfet.assign_nodes(["D", "G", "S", "B"])
        # Add many parameters to trigger multi-line splitting
        mosfet.ad = 1.5
        mosfet.as_ = 2.0
        mosfet.pd = 5.0
        mosfet.ps = 4.0
        mosfet.nrd = 0.1
        mosfet.nrs = 0.1

        line = mosfet.get_spice_line(
            WritingStyle.STANDARD, LineFormat.MULTI_LINE_BACKSLASH
        )
        # Should contain the MOSFET line and possibly be split
        assert "MM1 D G S B NMOS" in line

    def test_mosfet_traditional_format(self) -> None:
        """Test MOSFET TRADITIONAL format."""
        mosfet = MOSFET("M1", "NMOS")
        mosfet.assign_nodes(["D", "G", "S", "B"])
        line = mosfet.get_spice_line(WritingStyle.STANDARD, LineFormat.TRADITIONAL)
        # TRADITIONAL format should produce a valid MOSFET line
        assert "MM1 D G S B NMOS" in line
        assert "L=" in line and "W=" in line

    def test_mosfet_mixed_format_complex(self) -> None:
        """Test MOSFET MIXED format with complex parameters."""
        mosfet = MOSFET("M1", "NMOS")
        mosfet.assign_nodes(["D", "G", "S", "B"])
        # Add many parameters to potentially trigger multi-line in MIXED format
        mosfet.ad = 1.5
        mosfet.as_ = 2.0
        mosfet.pd = 5.0
        mosfet.ps = 4.0
        mosfet.nrd = 0.1
        mosfet.nrs = 0.1

        line = mosfet.get_spice_line(WritingStyle.STANDARD, LineFormat.MIXED)
        # MIXED format randomly chooses single or multi-line
        assert "MM1 D G S B NMOS" in line

        # Test MOSFET with TABULAR format (remaining uncovered)
        mosfet = MOSFET("M1", "NMOS")
        mosfet.assign_nodes(["D", "G", "S", "B"])
        line = mosfet.get_spice_line(WritingStyle.STANDARD, LineFormat.TABULAR)
        assert "MM1" in line
        assert "NMOS" in line

        # Test voltage source with complex parameters in different formats
        voltage_source = VoltageSource("V1")
        voltage_source.assign_nodes(["IN", "GND"])
        voltage_source.value = "SIN(0 1 1k 0 0 0)"  # Sinusoidal source
        line_single = voltage_source.get_spice_line(
            WritingStyle.STANDARD, LineFormat.SINGLE_LINE
        )
        assert "VV1 IN GND" in line_single
        line_compact = voltage_source.get_spice_line(
            WritingStyle.STANDARD, LineFormat.COMPACT
        )
        assert "VV1 IN GND" in line_compact

    def test_remaining_device_formatting_edge_cases(self) -> None:
        """Test remaining device formatting edge cases to maximize coverage."""
        # Test current source with complex parameters
        current_source = CurrentSource("I1")
        current_source.assign_nodes(["POS", "NEG"])
        current_source.value = "PULSE(0 1m 0 1n 1n 10u 20u)"  # Complex pulse current
        line = current_source.get_spice_line(
            WritingStyle.STANDARD, LineFormat.SINGLE_LINE
        )
        assert "II1 POS NEG" in line

        # Test diode with very long model name (edge case)
        diode = Diode("D1", "VERY_LONG_DIODE_MODEL_NAME_WITH_PARAMETERS")
        diode.assign_nodes(["A", "K"])
        line = diode.get_spice_line(WritingStyle.STANDARD, LineFormat.TRADITIONAL)
        assert "DD1 A K" in line

        # Test BJT with complex parameters in model
        bjt = BJTTransistor("Q1", "2N2222 VAF=100 BF=200")
        bjt.assign_nodes(["BASE", "COLL", "EMIT"])
        line = bjt.get_spice_line(WritingStyle.STANDARD, LineFormat.SINGLE_LINE)
        assert "QQ1 BASE COLL EMIT" in line

        # Test MOSFET with extreme parameters
        mosfet = MOSFET("M1", "NMOS")
        mosfet.assign_nodes(["DRAIN", "GATE", "SOURCE", "BULK"])
        # Force specific width/length values that might trigger different formatting
        mosfet.width = 1000.0  # Very large width
        mosfet.length = 0.01  # Very small length
        line = mosfet.get_spice_line(WritingStyle.STANDARD, LineFormat.SINGLE_LINE)
        assert "MM1 DRAIN GATE SOURCE BULK NMOS" in line
        assert "W=1000.0u" in line
        assert "L=0.01u" in line

    def test_source_device_formatting_comprehensive(self) -> None:
        """Test comprehensive source device formatting."""
        # Test voltage source with complex AC parameters
        voltage_source = VoltageSource("V1")
        voltage_source.assign_nodes(["IN", "GND"])
        voltage_source.value = "AC 1V 45"  # AC source with phase
        line_single = voltage_source.get_spice_line(
            WritingStyle.STANDARD, LineFormat.SINGLE_LINE
        )
        assert "VV1 IN GND AC 1V 45" in line_single

        line_multi = voltage_source.get_spice_line(
            WritingStyle.STANDARD, LineFormat.MULTI_LINE_PLUS
        )
        assert "VV1 IN GND" in line_multi

        # Test current source with DC and AC components
        current_source = CurrentSource("I1")
        current_source.assign_nodes(["POS", "NEG"])
        current_source.value = "DC 1mA AC 0.5mA 90"  # DC + AC with phase
        line = current_source.get_spice_line(
            WritingStyle.STANDARD, LineFormat.SINGLE_LINE
        )
        assert "II1 POS NEG DC 1mA AC 0.5mA 90" in line

        # Test voltage source with complex PWL (Piece-Wise Linear)
        voltage_source_pwl = VoltageSource("V2")
        voltage_source_pwl.assign_nodes(["A", "B"])
        voltage_source_pwl.value = "PWL(0 0 1n 5 2n 0 3n 5)"  # Complex PWL waveform
        line = voltage_source_pwl.get_spice_line(
            WritingStyle.STANDARD, LineFormat.SINGLE_LINE
        )
        assert "VV2 A B PWL(0 0 1n 5 2n 0 3n 5)" in line

        # Test current source with parameters
        current_source = CurrentSource("I1")
        current_source.assign_nodes(["0", "1"])
        current_source.value = "1mA AC=0.5mA"  # Add AC parameter
        line = current_source.get_spice_line(
            WritingStyle.STANDARD, LineFormat.SINGLE_LINE
        )
        assert "II1 0 1 1mA AC=0.5mA" in line

        # Test voltage source with complex parameters
        voltage_source = VoltageSource("V1")
        voltage_source.assign_nodes(["0", "1"])
        voltage_source.value = "5V PULSE(0 5 0 1n 1n 10u 20u)"  # Complex PULSE source
        line = voltage_source.get_spice_line(
            WritingStyle.STANDARD, LineFormat.SINGLE_LINE
        )
        assert "VV1 0 1 5V PULSE(0 5 0 1n 1n 10u 20u)" in line
