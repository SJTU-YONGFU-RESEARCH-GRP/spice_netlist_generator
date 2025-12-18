"""Random SPICE Netlist Generator.

This module provides a random SPICE netlist generator that creates connected
circuits using various electronic components with configurable formatting styles.
"""

import enum
import logging
import random
import string
from abc import ABC, abstractmethod
from dataclasses import dataclass

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DeviceType(enum.Enum):
    """Types of electronic devices available for netlist generation."""

    RESISTOR = "R"
    CAPACITOR = "C"
    INDUCTOR = "L"
    VOLTAGE_SOURCE = "V"
    CURRENT_SOURCE = "I"
    DIODE = "D"
    BJT_TRANSISTOR = "Q"
    MOSFET = "M"


class NamingConvention(enum.Enum):
    """Different naming conventions for components."""

    NUMERIC = "numeric"  # R1, R2, C1, C2, etc.
    ALPHABETIC = "alphabetic"  # Ra, Rb, Rc, etc.
    MIXED = "mixed"  # R1a, R2b, etc.
    RANDOM = "random"  # Random strings


class LineFormat(enum.Enum):
    """Different line formatting styles for SPICE netlists."""

    SINGLE_LINE = "single"  # All parameters on one line
    MULTI_LINE_PLUS = "multi_plus"  # Using + continuation (SPICE standard)
    MULTI_LINE_BACKSLASH = "multi_backslash"  # Using \ continuation
    TABULAR = "tabular"  # Fixed-width columns with tabs
    COMPACT = "compact"  # Minimal whitespace, no unnecessary spaces
    TRADITIONAL = "traditional"  # Classic SPICE indentation style
    MIXED = "mixed"  # Random mix of single and multi-line


class WritingStyle(enum.Enum):
    """Different writing styles for SPICE netlists."""

    COMPACT = "compact"
    """Compact style with minimal spacing."""

    STANDARD = "standard"
    """Standard SPICE style with proper formatting."""

    VERBOSE = "verbose"
    """Verbose style with detailed formatting."""


@dataclass
class NetlistConfig:
    """Configuration for random netlist generation."""

    device_types: list[DeviceType]
    """List of device types to include in the netlist."""

    num_devices: int
    """Number of devices to generate."""

    naming_convention: NamingConvention = NamingConvention.NUMERIC
    """Naming convention for components."""

    line_format: LineFormat = LineFormat.SINGLE_LINE
    """Line formatting style."""

    writing_style: WritingStyle = WritingStyle.STANDARD
    """Overall writing style."""

    include_comments: bool = True
    """Whether to include explanatory comments."""

    include_analysis: bool = True
    """Whether to include analysis commands."""

    analysis_type: str = "dc_tran"
    """Type of analysis to include in netlist."""

    seed: int | None = None
    """Random seed for reproducible generation."""


class Device(ABC):
    """Abstract base class for electronic devices."""

    def __init__(self, device_type: DeviceType, name: str) -> None:
        """Initialize device.

        Args:
            device_type: Type of the device.
            name: Name of the device.
        """
        self.device_type = device_type
        self.name = name
        self.nodes: list[str] = []

    @abstractmethod
    def get_spice_line(self, style: WritingStyle, format_type: LineFormat) -> str:
        """Generate SPICE line for this device.

        Args:
            style: Writing style to use.
            format_type: Line formatting to use.

        Returns:
            SPICE-formatted line(s).
        """
        pass

    @abstractmethod
    def get_required_nodes(self) -> int:
        """Get the number of nodes required by this device.

        Returns:
            Number of nodes this device connects to.
        """
        pass

    def assign_nodes(self, available_nodes: list[str]) -> None:
        """Assign nodes to this device.

        Args:
            available_nodes: List of available node names.
        """
        required = self.get_required_nodes()
        if len(available_nodes) < required:
            # Generate new nodes if needed
            max_node_num = 0
            for node in available_nodes:
                if node.isdigit():
                    max_node_num = max(max_node_num, int(node))
            for i in range(required - len(available_nodes)):
                available_nodes.append(str(max_node_num + i + 1))

        self.nodes = available_nodes[:required]


class TwoTerminalDevice(Device):
    """Base class for two-terminal devices (R, C, L, etc.)."""

    def __init__(self, device_type: DeviceType, name: str, value: str) -> None:
        """Initialize two-terminal device.

        Args:
            device_type: Type of the device.
            name: Name of the device.
            value: Value of the device.
        """
        super().__init__(device_type, name)
        self.value = value

    def get_required_nodes(self) -> int:
        """Get the number of nodes required (2 for two-terminal devices)."""
        return 2

    def get_spice_line(self, style: WritingStyle, format_type: LineFormat) -> str:
        """Generate SPICE line for two-terminal device."""
        if len(self.nodes) < 2:
            raise ValueError(
                f"Device {self.name} requires 2 nodes, got {len(self.nodes)}"
            )

        base_line = f"{self.device_type.value}{self.name} {self.nodes[0]} {self.nodes[1]} {self.value}"

        if format_type == LineFormat.SINGLE_LINE:
            return base_line
        elif format_type == LineFormat.MULTI_LINE_PLUS:
            # Split into multiple lines with + continuation
            parts = base_line.split()
            if len(parts) > 4:  # If more than basic elements, split
                first_line = f"{parts[0]} {parts[1]} {parts[2]} {parts[3]}"
                remaining = " ".join(parts[4:])
                return f"{first_line}\n+ {remaining}"
            return base_line
        elif format_type == LineFormat.MULTI_LINE_BACKSLASH:
            # Split into multiple lines with \ continuation
            parts = base_line.split()
            if len(parts) > 4:  # If more than basic elements, split
                first_line = f"{parts[0]} {parts[1]} {parts[2]} {parts[3]}"
                remaining = " ".join(parts[4:])
                return f"{first_line} \\\n  {remaining}"
            return base_line
        elif format_type == LineFormat.TABULAR:
            # Fixed-width tabular format
            parts = base_line.split()
            device_name = parts[0]
            nodes = " ".join(parts[1:5]) if len(parts) >= 5 else " ".join(parts[1:])
            value = " ".join(parts[5:]) if len(parts) > 5 else ""
            return f"{device_name:<8}{nodes:<12}{value}"
        elif format_type == LineFormat.COMPACT:
            # Minimal format with no extra spaces
            return base_line.replace("  ", " ").strip()
        elif format_type == LineFormat.TRADITIONAL:
            # Traditional SPICE style with specific indentation
            parts = base_line.split()
            if len(parts) >= 4:
                return f"     {parts[0]} {parts[1]} {parts[2]} {parts[3]} {' '.join(parts[4:])}"
            return f"     {base_line}"
        else:  # MIXED
            # Random choice between single and multi-line
            if random.choice([True, False]):
                return base_line  # Single line
            else:
                # Multi-line with + continuation
                parts = base_line.split()
                if len(parts) > 4:
                    first_line = f"{parts[0]} {parts[1]} {parts[2]} {parts[3]}"
                    remaining = " ".join(parts[4:])
                    return f"{first_line}\n+ {remaining}"
                return base_line


class Resistor(TwoTerminalDevice):
    """Resistor device."""

    def __init__(self, name: str) -> None:
        """Initialize resistor with random value."""
        value = random.choice(
            [
                f"{random.randint(1, 1000)}",
                f"{random.randint(1, 100)}k",
                f"{random.uniform(0.1, 10):.1f}M",
            ]
        )
        super().__init__(DeviceType.RESISTOR, name, value)


class Capacitor(TwoTerminalDevice):
    """Capacitor device."""

    def __init__(self, name: str) -> None:
        """Initialize capacitor with random value."""
        value = random.choice(
            [
                f"{random.randint(1, 1000)}p",
                f"{random.randint(1, 100)}n",
                f"{random.uniform(0.1, 10):.1f}u",
                f"{random.uniform(0.1, 10):.1f}m",
            ]
        )
        super().__init__(DeviceType.CAPACITOR, name, value)


class Inductor(TwoTerminalDevice):
    """Inductor device."""

    def __init__(self, name: str) -> None:
        """Initialize inductor with random value."""
        value = random.choice(
            [
                f"{random.randint(1, 1000)}n",
                f"{random.uniform(0.1, 10):.1f}u",
                f"{random.uniform(0.1, 10):.1f}m",
            ]
        )
        super().__init__(DeviceType.INDUCTOR, name, value)


class VoltageSource(TwoTerminalDevice):
    """Voltage source device."""

    def __init__(self, name: str) -> None:
        """Initialize voltage source with random value."""
        value = random.choice(
            [
                f"{random.uniform(1, 24):.1f}V",
                f"DC {random.uniform(1, 24):.1f}",
                f"SIN(0 {random.uniform(1, 10):.1f} {random.randint(100, 10000)})",
            ]
        )
        super().__init__(DeviceType.VOLTAGE_SOURCE, name, value)


class CurrentSource(TwoTerminalDevice):
    """Current source device."""

    def __init__(self, name: str) -> None:
        """Initialize current source with random value."""
        value = random.choice(
            [
                f"{random.uniform(0.001, 1):.3f}A",
                f"DC {random.uniform(0.001, 1):.3f}",
                f"PULSE(0 {random.uniform(0.001, 0.1):.3f} 0 1n 1n {random.uniform(1, 10)}u)",
            ]
        )
        super().__init__(DeviceType.CURRENT_SOURCE, name, value)


class Diode(Device):
    """Diode device."""

    def __init__(self, name: str, model: str = "1N4148") -> None:
        """Initialize diode."""
        super().__init__(DeviceType.DIODE, name)
        self.model = model

    def get_required_nodes(self) -> int:
        """Get the number of nodes required (2 for diode)."""
        return 2

    def get_spice_line(self, style: WritingStyle, format_type: LineFormat) -> str:
        """Generate SPICE line for diode."""
        if len(self.nodes) < 2:
            raise ValueError(
                f"Diode {self.name} requires 2 nodes, got {len(self.nodes)}"
            )

        base_line = f"{self.device_type.value}{self.name} {self.nodes[0]} {self.nodes[1]} {self.model}"

        if format_type == LineFormat.SINGLE_LINE:
            return base_line
        elif format_type == LineFormat.MULTI_LINE_PLUS:
            return base_line  # Diodes typically don't need multi-line
        elif format_type == LineFormat.MULTI_LINE_BACKSLASH:
            return base_line  # Diodes typically don't need multi-line
        elif format_type == LineFormat.TABULAR:
            # Tabular format for diodes
            parts = base_line.split()
            return f"{parts[0]:<8}{parts[1]:<8}{parts[2]:<8}{parts[3]}"
        elif format_type == LineFormat.COMPACT:
            return base_line.replace("  ", " ").strip()
        elif format_type == LineFormat.TRADITIONAL:
            return f"     {base_line}"
        else:  # MIXED
            return base_line  # Diodes stay single-line in mixed mode


class BJTTransistor(Device):
    """BJT transistor device."""

    def __init__(self, name: str, model: str = None) -> None:
        """Initialize BJT transistor."""
        super().__init__(DeviceType.BJT_TRANSISTOR, name)
        # Randomly choose between NPN and PNP models
        self.model = model or random.choice(["2N2222", "2N2907"])

    def get_required_nodes(self) -> int:
        """Get the number of nodes required (3 for BJT: collector, base, emitter)."""
        return 3

    def get_spice_line(self, style: WritingStyle, format_type: LineFormat) -> str:
        """Generate SPICE line for BJT."""
        if len(self.nodes) < 3:
            raise ValueError(f"BJT {self.name} requires 3 nodes, got {len(self.nodes)}")

        base_line = f"{self.device_type.value}{self.name} {self.nodes[0]} {self.nodes[1]} {self.nodes[2]} {self.model}"

        if format_type == LineFormat.SINGLE_LINE:
            return base_line
        elif format_type == LineFormat.MULTI_LINE_PLUS:
            return base_line  # BJTs typically don't need multi-line
        elif format_type == LineFormat.MULTI_LINE_BACKSLASH:
            return base_line  # BJTs typically don't need multi-line
        elif format_type == LineFormat.TABULAR:
            # Tabular format for BJTs
            parts = base_line.split()
            return f"{parts[0]:<8}{parts[1]:<8}{parts[2]:<8}{parts[3]:<8}{parts[4]}"
        elif format_type == LineFormat.COMPACT:
            return base_line.replace("  ", " ").strip()
        elif format_type == LineFormat.TRADITIONAL:
            return f"     {base_line}"
        else:  # MIXED
            return base_line  # BJTs stay single-line in mixed mode


class MOSFET(Device):
    """MOSFET device with realistic W/L parameters."""

    def __init__(self, name: str, model: str = None) -> None:
        """Initialize MOSFET with random W/L parameters."""
        super().__init__(DeviceType.MOSFET, name)
        # Randomly choose between NMOS and PMOS models
        self.model = model or random.choice(["NMOS", "PMOS"])

        # Generate realistic W and L parameters
        # L (length): 0.1u to 1u (typical process lengths)
        # W (width): 1u to 100u (depending on current requirements)
        self.length = random.choice(
            [0.1, 0.13, 0.18, 0.25, 0.35, 0.5, 0.7, 1.0]
        )  # Common process lengths
        self.width = random.uniform(
            0.5, 100.0
        )  # Width in micrometers, can be fractional

        # Optional additional parameters (sometimes included)
        self.include_ad_as = random.choice([True, False])  # Area/perimeter parameters
        if self.include_ad_as:
            # Generate reasonable area values based on width
            self.ad = random.uniform(self.width * 0.1, self.width * 2.0)  # Drain area
            self.as_ = random.uniform(self.width * 0.1, self.width * 2.0)  # Source area
            self.pd = random.uniform(self.width * 2, self.width * 4)  # Drain perimeter
            self.ps = random.uniform(self.width * 2, self.width * 4)  # Source perimeter

    def get_required_nodes(self) -> int:
        """Get the number of nodes required (4 for MOSFET: drain, gate, source, bulk)."""
        return 4

    def get_spice_line(self, style: WritingStyle, format_type: LineFormat) -> str:
        """Generate SPICE line for MOSFET with W/L and optional AD/AS/PD/PS parameters."""
        if len(self.nodes) < 4:
            raise ValueError(
                f"MOSFET {self.name} requires 4 nodes, got {len(self.nodes)}"
            )

        # Format W and L parameters
        w_param = f"W={self.width:.1f}u"
        l_param = f"L={self.length:.2f}u"

        base_line = f"{self.device_type.value}{self.name} {self.nodes[0]} {self.nodes[1]} {self.nodes[2]} {self.nodes[3]} {self.model} {l_param} {w_param}"

        # Optionally add area/perimeter parameters for more realistic modeling
        if hasattr(self, "include_ad_as") and self.include_ad_as:
            ad_param = f"AD={self.ad:.2f}p"
            as_param = f"AS={self.as_:.2f}p"
            pd_param = f"PD={self.pd:.1f}u"
            ps_param = f"PS={self.ps:.1f}u"
            base_line += f" {ad_param} {as_param} {pd_param} {ps_param}"

        if format_type == LineFormat.SINGLE_LINE:
            return base_line
        elif format_type == LineFormat.MULTI_LINE_PLUS:
            # Split into multiple lines with + continuation for MOSFETs with many parameters
            parts = base_line.split()
            if len(parts) > 8:  # If has W/L and additional parameters, split
                first_line = f"{parts[0]} {parts[1]} {parts[2]} {parts[3]} {parts[4]} {parts[5]} {parts[6]} {parts[7]}"
                remaining = " ".join(parts[8:])
                return f"{first_line}\n+ {remaining}"
            return base_line
        elif format_type == LineFormat.MULTI_LINE_BACKSLASH:
            # Split into multiple lines with \ continuation for MOSFETs with many parameters
            parts = base_line.split()
            if len(parts) > 8:  # If has W/L and additional parameters, split
                first_line = f"{parts[0]} {parts[1]} {parts[2]} {parts[3]} {parts[4]} {parts[5]} {parts[6]} {parts[7]}"
                remaining = " ".join(parts[8:])
                return f"{first_line} \\\n  {remaining}"
            return base_line
        elif format_type == LineFormat.TABULAR:
            # Fixed-width tabular format for MOSFETs
            parts = base_line.split()
            device_name = parts[0]
            nodes = f"{parts[1]} {parts[2]} {parts[3]} {parts[4]}"
            model = parts[5]
            params = " ".join(parts[6:]) if len(parts) > 6 else ""
            return f"{device_name:<8}{nodes:<12}{model:<8}{params}"
        elif format_type == LineFormat.COMPACT:
            # Minimal format for MOSFETs
            return base_line.replace("  ", " ").strip()
        elif format_type == LineFormat.TRADITIONAL:
            # Traditional SPICE MOSFET format
            parts = base_line.split()
            if len(parts) >= 6:
                return f"M{parts[0][1:]} {parts[1]} {parts[2]} {parts[3]} {parts[4]} {parts[5]} {' '.join(parts[6:])}"
            return f"     {base_line}"
        else:  # MIXED
            # Random choice for MOSFETs
            if random.choice([True, False]):
                return base_line  # Single line
            else:
                # Multi-line with + continuation
                parts = base_line.split()
                if len(parts) > 8:
                    first_line = f"{parts[0]} {parts[1]} {parts[2]} {parts[3]} {parts[4]} {parts[5]} {parts[6]} {parts[7]}"
                    remaining = " ".join(parts[8:])
                    return f"{first_line}\n+ {remaining}"
                return base_line


class CircuitGraph:
    """Graph structure to ensure circuit connectivity."""

    def __init__(self) -> None:
        """Initialize circuit graph."""
        self.nodes: set[str] = set()
        self.edges: list[tuple[str, str]] = []

    def add_device(self, device: Device) -> None:
        """Add a device to the graph.

        Args:
            device: Device to add.
        """
        for node in device.nodes:
            self.nodes.add(node)

        # Add edges between consecutive nodes
        for i in range(len(device.nodes) - 1):
            self.edges.append((device.nodes[i], device.nodes[i + 1]))

    def is_connected(self) -> bool:
        """Check if the circuit graph is connected from ground node.

        Returns:
            True if all nodes are reachable from ground (node "0"), False otherwise.
        """
        if not self.nodes:
            return False

        # Always start from ground node "0" for proper SPICE connectivity
        ground_node = "0"
        if ground_node not in self.nodes:
            return False

        # DFS from ground node
        visited: set[str] = set()

        def dfs(node: str) -> None:
            visited.add(node)
            for edge in self.edges:
                if edge[0] == node and edge[1] not in visited:
                    dfs(edge[1])
                elif edge[1] == node and edge[0] not in visited:
                    dfs(edge[0])

        dfs(ground_node)
        return len(visited) == len(self.nodes)

    def ensure_connectivity(self, devices: list[Device]) -> None:
        """Ensure the circuit is fully connected by connecting all devices to ground.

        This method ensures that every device in the circuit is reachable from
        the ground node, preventing floating subcircuits that cause singular matrix errors.

        Args:
            devices: List of devices in the circuit.
        """
        ground_node = "0"

        # Ensure ground node exists in our node set
        if ground_node not in self.nodes:
            self.nodes.add(ground_node)

        # Collect all nodes that are reachable from ground
        reachable_nodes: set[str] = set()

        def mark_reachable(node: str) -> None:
            if node in reachable_nodes:
                return
            reachable_nodes.add(node)
            for edge in self.edges:
                if edge[0] == node:
                    mark_reachable(edge[1])
                elif edge[1] == node:
                    mark_reachable(edge[0])

        mark_reachable(ground_node)

        # Find devices that are not connected to ground
        disconnected_devices = []
        for device in devices:
            device_reachable = any(node in reachable_nodes for node in device.nodes)
            if not device_reachable:
                disconnected_devices.append(device)

        # Connect disconnected devices to ground
        for device in disconnected_devices:
            # Find a suitable node to connect to ground
            # Prefer nodes that are already in the reachable set
            connectable_nodes = [
                node for node in device.nodes if node in reachable_nodes
            ]
            if not connectable_nodes:
                # If no nodes are reachable, connect any node
                connectable_nodes = device.nodes

            connect_node = random.choice(connectable_nodes)
            if connect_node != ground_node:
                self.edges.append((connect_node, ground_node))
                mark_reachable(connect_node)  # Update reachable set
                print(
                    f"[INFO] Connected floating device {device.name} (node {connect_node}) to ground"
                )

        # Final verification
        final_reachable: set[str] = set()
        mark_reachable(ground_node)

        if len(final_reachable) < len(self.nodes):
            print(
                f"[WARNING] Circuit still has {len(self.nodes) - len(final_reachable)} unreachable nodes"
            )
            # Force connect all remaining nodes to ground as last resort
            for node in self.nodes:
                if node not in final_reachable and node != ground_node:
                    self.edges.append((node, ground_node))
                    print(f"[INFO] Force-connected unreachable node {node} to ground")

    def _has_path_to_ground(self, start_node: str, ground_node: str) -> bool:
        """Check if there's a path from start_node to ground_node.

        Args:
            start_node: Node to start search from
            ground_node: Ground node to reach

        Returns:
            True if path exists, False otherwise
        """
        if start_node == ground_node:
            return True

        visited: set[str] = set()

        def dfs(node: str) -> bool:
            if node == ground_node:
                return True
            visited.add(node)
            for edge in self.edges:
                next_node = None
                if edge[0] == node and edge[1] not in visited:
                    next_node = edge[1]
                elif edge[1] == node and edge[0] not in visited:
                    next_node = edge[0]

                if next_node and dfs(next_node):
                    return True
            return False

        return dfs(start_node)


class RandomNetlistGenerator:
    """Random SPICE netlist generator with connectivity guarantees."""

    def __init__(self, config: NetlistConfig) -> None:
        """Initialize the random netlist generator.

        Args:
            config: Configuration for netlist generation.
        """
        self.config = config

        # Device creation functions
        self.device_factories = {
            DeviceType.RESISTOR: lambda name: Resistor(name),
            DeviceType.CAPACITOR: lambda name: Capacitor(name),
            DeviceType.INDUCTOR: lambda name: Inductor(name),
            DeviceType.VOLTAGE_SOURCE: lambda name: VoltageSource(name),
            DeviceType.CURRENT_SOURCE: lambda name: CurrentSource(name),
            DeviceType.DIODE: lambda name: Diode(name),
            DeviceType.BJT_TRANSISTOR: lambda name: BJTTransistor(name),
            DeviceType.MOSFET: lambda name: MOSFET(name),
        }

    def generate_netlist(self) -> str:
        """Generate a random SPICE netlist.

        Returns:
            Complete SPICE netlist as a string.
        """
        # Set seed for reproducible generation
        if self.config.seed is not None:
            random.seed(self.config.seed)

        logger.info(f"Generating netlist with {self.config.num_devices} devices")

        # Generate devices
        devices = self._generate_devices()

        # Ensure connectivity
        graph = CircuitGraph()
        for device in devices:
            graph.add_device(device)

        if not graph.is_connected():
            logger.info("Circuit not connected, adding connections")
            graph.ensure_connectivity(devices)

        # Generate netlist lines
        header = self._generate_header()
        device_lines = self._generate_device_lines(devices)
        model_lines = self._generate_models()
        analysis_lines = (
            self._generate_analysis() if self.config.include_analysis else []
        )

        # Combine all parts (models go after devices but before analysis)
        netlist_parts = (
            [header] + device_lines + model_lines + analysis_lines + [".END"]
        )

        return "\n".join(netlist_parts)

    def _generate_devices(self) -> list[Device]:
        """Generate random devices with proper connectivity and guaranteed sources.

        For ngspice compatibility, ensures at least one source is present and
        creates a proper circuit topology.

        Returns:
            List of generated devices.
        """
        devices: list[Device] = []
        available_nodes = ["0"]  # Start with ground node
        node_counter = 1

        # Separate source and non-source device types
        source_types = [DeviceType.VOLTAGE_SOURCE, DeviceType.CURRENT_SOURCE]
        non_source_types = [
            dt for dt in self.config.device_types if dt not in source_types
        ]

        # Ensure we have at least one source type available
        available_sources = [
            dt for dt in self.config.device_types if dt in source_types
        ]
        if not available_sources:
            # If no sources specified, add voltage source by default
            available_sources = [DeviceType.VOLTAGE_SOURCE]

        # Calculate how many sources to include (1-3 sources maximum)
        num_sources = min(
            len(available_sources),
            random.randint(1, min(3, self.config.num_devices // 10 + 1)),
        )

        # For large circuits, limit inductors to prevent singular matrix issues
        max_inductors = min(
            5, self.config.num_devices // 15 + 1
        )  # Max 5 inductors, or 1 per 15 devices
        inductor_count = 0

        # Generate sources first
        for i in range(num_sources):
            # Select source type (prefer voltage sources for ngspice compatibility)
            if DeviceType.VOLTAGE_SOURCE in available_sources:
                device_type = DeviceType.VOLTAGE_SOURCE
            else:
                device_type = random.choice(available_sources)

            name = self._generate_device_name(device_type, i + 1)
            device = self.device_factories[device_type](name)

            # Sources typically connect between ground and a new node
            device.nodes = ["0", str(node_counter)]
            node_counter += 1
            available_nodes.append(device.nodes[1])

            devices.append(device)

        # Generate remaining devices
        remaining_devices = self.config.num_devices - num_sources
        for i in range(remaining_devices):
            # Select from non-source types, or all types if only sources were specified
            available_types = (
                non_source_types if non_source_types else self.config.device_types
            )
            if not available_types:
                available_types = [DeviceType.RESISTOR]  # Fallback

            # Limit inductors in large circuits to prevent singular matrix issues
            if (
                DeviceType.INDUCTOR in available_types
                and inductor_count >= max_inductors
            ):
                # Remove inductors from available types if limit reached
                available_types = [
                    t for t in available_types if t != DeviceType.INDUCTOR
                ]

            device_type = random.choice(available_types)

            # Track inductor count
            if device_type == DeviceType.INDUCTOR:
                inductor_count += 1
            name = self._generate_device_name(device_type, num_sources + i + 1)
            device = self.device_factories[device_type](name)

            # Ensure we have enough nodes for this device
            required_nodes = device.get_required_nodes()
            while len(available_nodes) < required_nodes:
                available_nodes.append(str(node_counter))
                node_counter += 1

            # Assign nodes with improved connectivity strategy
            if device.device_type in source_types:
                # Sources: always connect one terminal to ground if available
                if "0" in available_nodes and len(available_nodes) >= 2:
                    ground_node = "0"
                    other_node = random.choice(
                        [n for n in available_nodes if n != ground_node]
                    )
                    device.nodes = [ground_node, other_node]
                else:
                    device.nodes = random.sample(available_nodes, 2)
            elif device.device_type == DeviceType.INDUCTOR:
                # Special handling for inductors to prevent singular matrix issues
                # Inductors should connect to existing well-connected nodes
                if len(available_nodes) >= 3:
                    # Avoid creating new branches - connect to established circuit nodes
                    device.nodes = random.sample(
                        available_nodes[: max(3, len(available_nodes) // 2)], 2
                    )
                else:
                    device.nodes = random.sample(available_nodes, 2)
            else:
                # For non-source devices, prefer connecting to ground-connected nodes
                # This is a simpler heuristic: prefer nodes that include ground
                preferred_nodes = available_nodes
                if "0" in available_nodes and len(available_nodes) > 1:
                    # Bias toward including ground in connections for better connectivity
                    if random.random() < 0.7:  # 70% chance to include ground
                        if required_nodes == 2:
                            device.nodes = [
                                "0",
                                random.choice([n for n in available_nodes if n != "0"]),
                            ]
                        else:
                            # For 3+ terminal devices, include ground and random others
                            other_nodes = random.sample(
                                [n for n in available_nodes if n != "0"],
                                min(required_nodes - 1, len(available_nodes) - 1),
                            )
                            device.nodes = ["0"] + other_nodes
                            # Fill remaining slots if needed
                            while len(device.nodes) < required_nodes:
                                new_node = str(node_counter)
                                device.nodes.append(new_node)
                                node_counter += 1
                    else:
                        # Normal random selection
                        device.nodes = random.sample(
                            available_nodes, min(required_nodes, len(available_nodes))
                        )
                else:
                    # Fallback to normal random selection
                    device.nodes = random.sample(
                        available_nodes, min(required_nodes, len(available_nodes))
                    )

                # Ensure we have exactly the right number of nodes
                while len(device.nodes) < required_nodes:
                    new_node = str(node_counter)
                    device.nodes.append(new_node)
                    node_counter += 1

                if required_nodes == 2:
                    if len(preferred_nodes) >= 2:
                        device.nodes = random.sample(preferred_nodes, 2)
                    else:
                        device.nodes = random.sample(available_nodes, 2)
                elif required_nodes == 3:
                    if len(preferred_nodes) >= 3:
                        device.nodes = random.sample(preferred_nodes, 3)
                    elif len(available_nodes) >= 3:
                        device.nodes = random.sample(available_nodes, 3)
                    else:
                        # Add new nodes
                        device.nodes = available_nodes + [
                            str(node_counter + j)
                            for j in range(3 - len(available_nodes))
                        ]
                        node_counter += 3 - len(available_nodes)
                elif required_nodes == 4:
                    if len(preferred_nodes) >= 4:
                        device.nodes = random.sample(preferred_nodes, 4)
                    elif len(available_nodes) >= 4:
                        device.nodes = random.sample(available_nodes, 4)
                    else:
                        # Add new nodes
                        device.nodes = available_nodes + [
                            str(node_counter + j)
                            for j in range(4 - len(available_nodes))
                        ]
                        node_counter += 4 - len(available_nodes)

            # Add any new nodes to the available pool and graph
            for node in device.nodes:
                if node not in available_nodes:
                    available_nodes.append(node)
                    self.nodes.add(node)

            devices.append(device)

        return devices

    def _generate_device_name(self, device_type: DeviceType, index: int) -> str:
        """Generate device name based on naming convention.

        Args:
            device_type: Type of device.
            index: Sequential index.

        Returns:
            Generated device name.
        """
        if self.config.naming_convention == NamingConvention.NUMERIC:
            return str(index)
        elif self.config.naming_convention == NamingConvention.ALPHABETIC:
            return string.ascii_lowercase[index - 1]
        elif self.config.naming_convention == NamingConvention.MIXED:
            letter = string.ascii_lowercase[(index - 1) % 26]
            number = (index - 1) // 26 + 1
            return f"{number}{letter}"
        else:  # RANDOM
            return "".join(random.choices(string.ascii_letters + string.digits, k=3))

    def _generate_header(self) -> str:
        """Generate netlist header.

        Returns:
            Header string.
        """
        header = "* Random SPICE Netlist"

        if self.config.include_comments:
            header += f"\n* Generated with {self.config.num_devices} devices"
            header += f"\n* Device types: {', '.join(dt.value for dt in self.config.device_types)}"
            header += f"\n* Naming: {self.config.naming_convention.value}"
            header += f"\n* Format: {self.config.line_format.value}"

        return header

    def _generate_device_lines(self, devices: list[Device]) -> list[str]:
        """Generate device lines.

        Args:
            devices: List of devices.

        Returns:
            List of SPICE lines for devices.
        """
        lines: list[str] = []

        for device in devices:
            line = device.get_spice_line(
                self.config.writing_style, self.config.line_format
            )

            if self.config.include_comments:
                comment = f" ; {device.device_type.value} device"
                if self.config.writing_style == WritingStyle.VERBOSE:
                    line = f"{line:<40}{comment}"
                else:
                    line += comment

            lines.append(line)

        return lines

    def _generate_models(self) -> list[str]:
        """Generate model definitions for ngspice compatibility.

        Returns:
            List of model definition lines.
        """
        models = []

        # Check if we have any devices that need models
        has_diodes = any(dt == DeviceType.DIODE for dt in self.config.device_types)
        has_bjt = any(
            dt == DeviceType.BJT_TRANSISTOR for dt in self.config.device_types
        )
        has_mosfet = any(dt == DeviceType.MOSFET for dt in self.config.device_types)

        if has_diodes or has_bjt or has_mosfet:
            models.append("* SPICE Model Definitions")

            if has_diodes:
                # Standard diode model (1N4148)
                models.append(
                    ".MODEL 1N4148 D (IS=2.52E-9 RS=0.568 N=1.752 CJO=4E-12 M=0.4 TT=20E-9)"
                )

            if has_bjt:
                # Standard BJT models (2N2222 NPN, 2N2907 PNP)
                models.append(".MODEL 2N2222 NPN (IS=1E-14 BF=200 NF=0.99 VAF=100")
                models.append(
                    "+            IKF=0.3 ISE=1E-13 NE=1.5 BR=3 NR=0.99 VAR=25"
                )
                models.append(
                    "+            IKR=0.3 ISC=1E-13 NC=1.5 RB=10 IRB=0.1 RBM=5"
                )
                models.append(
                    "+            RE=0.4 RC=0.3 CJE=4E-12 TF=0.6E-9 CJC=1E-12 TR=1E-8)"
                )
                models.append(".MODEL 2N2907 PNP (IS=1E-14 BF=200 NF=0.99 VAF=100")
                models.append(
                    "+            IKF=0.3 ISE=1E-13 NE=1.5 BR=3 NR=0.99 VAR=25"
                )
                models.append(
                    "+            IKR=0.3 ISC=1E-13 NC=1.5 RB=10 IRB=0.1 RBM=5"
                )
                models.append(
                    "+            RE=0.4 RC=0.3 CJE=4E-12 TF=0.6E-9 CJC=1E-12 TR=1E-8)"
                )

            if has_mosfet:
                # Standard MOSFET models (NMOS and PMOS)
                models.append(".MODEL NMOS NMOS (LEVEL=1 VTO=0.7 KP=110E-6 LAMBDA=0.04")
                models.append("+            TOX=9E-9 NSUB=1E17 GAMMA=0.4 PHI=0.7)")
                models.append(".MODEL PMOS PMOS (LEVEL=1 VTO=-0.7 KP=50E-6 LAMBDA=0.05")
                models.append("+            TOX=9E-9 NSUB=1E17 GAMMA=0.5 PHI=0.8)")

        return models

    def _generate_analysis(self) -> list[str]:
        """Generate analysis commands based on analysis type.

        Returns:
            List of analysis command lines.
        """
        analysis_commands = []

        if self.config.analysis_type in ["op", "dc_tran"]:
            analysis_commands.append(".OP")

        if self.config.analysis_type == "ac":
            analysis_commands.append(".AC DEC 10 1 1MEG")

        if self.config.analysis_type in ["tran", "dc_tran"]:
            analysis_commands.append(".TRAN 1u 10m")

        if self.config.analysis_type == "dc":
            analysis_commands.append(".DC V1 0 10 0.1")

        return analysis_commands
