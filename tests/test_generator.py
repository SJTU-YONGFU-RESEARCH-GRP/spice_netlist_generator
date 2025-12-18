"""Tests for netlist generator module."""

import pytest

from netlist_generator.generator import (
    MOSFET,
    BJTTransistor,
    Capacitor,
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
