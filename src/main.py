#!/usr/bin/env python3
"""Command-line interface for Random SPICE Netlist Generator.

This module provides a CLI for generating random SPICE netlists with
configurable device types, sizes, and formatting styles.
"""

import argparse
import random
import subprocess
import sys
from pathlib import Path
from typing import List, Optional

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from netlist_generator.generator import (
    RandomNetlistGenerator,
    NetlistConfig,
    DeviceType,
    NamingConvention,
    LineFormat,
    WritingStyle
)


def parse_device_types(device_str: str) -> List[DeviceType]:
    """Parse comma-separated device types string.

    Args:
        device_str: Comma-separated string of device types.

    Returns:
        List of DeviceType enums.

    Raises:
        ValueError: If invalid device type is specified.
    """
    device_map = {
        'r': DeviceType.RESISTOR,
        'c': DeviceType.CAPACITOR,
        'l': DeviceType.INDUCTOR,
        'v': DeviceType.VOLTAGE_SOURCE,
        'i': DeviceType.CURRENT_SOURCE,
        'd': DeviceType.DIODE,
        'q': DeviceType.BJT_TRANSISTOR,
        'm': DeviceType.MOSFET,
        'resistor': DeviceType.RESISTOR,
        'capacitor': DeviceType.CAPACITOR,
        'inductor': DeviceType.INDUCTOR,
        'voltage': DeviceType.VOLTAGE_SOURCE,
        'current': DeviceType.CURRENT_SOURCE,
        'diode': DeviceType.DIODE,
        'bjt': DeviceType.BJT_TRANSISTOR,
        'mosfet': DeviceType.MOSFET,
    }

    device_types = []
    for device in device_str.split(','):
        device = device.strip().lower()
        if device not in device_map:
            available = ', '.join(device_map.keys())
            raise ValueError(f"Unknown device type: {device}. Available: {available}")
        device_types.append(device_map[device])

    # Remove duplicates while preserving order
    seen = set()
    unique_device_types = []
    for dt in device_types:
        if dt not in seen:
            seen.add(dt)
            unique_device_types.append(dt)

    return unique_device_types


def ensure_sources_for_ngspice(device_types: List[DeviceType]) -> List[DeviceType]:
    """Ensure device types include sources for ngspice compatibility.

    Args:
        device_types: List of device types specified by user.

    Returns:
        Device types with sources added if necessary.
    """
    source_types = [DeviceType.VOLTAGE_SOURCE, DeviceType.CURRENT_SOURCE]
    has_sources = any(dt in source_types for dt in device_types)

    if not has_sources:
        # Add voltage source for ngspice compatibility
        device_types = device_types + [DeviceType.VOLTAGE_SOURCE]
        print("[INFO] Added voltage source for ngspice compatibility")

    return device_types


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser for CLI.

    Returns:
        Configured argument parser.
    """
    parser = argparse.ArgumentParser(
        description="Random SPICE Netlist Generator (ngspice compatible)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s -t 3 -n 10                                    # Quick random netlist
  %(prog)s -d r,c,v -n 10 -o circuit.cir                 # Custom device types
  %(prog)s -t 5 -n 20 --format tabular                   # Tabular column format
  %(prog)s --devices r,c,d,q -n 15 --format compact      # Minimal whitespace
  %(prog)s -d r,c,l,v -n 12 --format traditional         # Classic SPICE style
  %(prog)s --run-ngspice                                # Generate & simulate (DC+TRAN)

Note: Voltage/current sources, SPICE model definitions, and realistic MOSFET W/L parameters are automatically added for ngspice compatibility. Inductor count is limited in large circuits to prevent singular matrix issues.

Device Types (short or long form):
  r, resistor     - Resistor
  c, capacitor    - Capacitor
  l, inductor     - Inductor
  v, voltage      - Voltage source
  i, current      - Current source
  d, diode        - Diode
  q, bjt          - BJT transistor
  m, mosfet       - MOSFET transistor

Line Formats:
  single           - All parameters on one line
  multi_plus       - Multi-line with + continuation (SPICE standard)
  multi_backslash  - Multi-line with \ continuation
  tabular          - Fixed-width columns with alignment
  compact          - Minimal whitespace
  traditional      - Classic SPICE indentation
  mixed            - Random mix of single and multi-line

Analysis Types:
  op      - Operating point analysis
  ac      - AC small-signal analysis
  tran    - Transient time-domain analysis
  dc      - DC sweep analysis
  dc_tran - Combined DC and transient analysis (default)
        """
    )

    # Create mutually exclusive group for device specification
    device_group = parser.add_mutually_exclusive_group(required=True)

    device_group.add_argument(
        '-t', '--num-types',
        type=int,
        choices=range(1, 9),  # 1-8 device types available
        help='Number of random device types to include (1-8)'
    )

    device_group.add_argument(
        '-d', '--devices',
        help='Comma-separated list of device types to include'
    )

    parser.add_argument(
        '-n', '--num-devices',
        type=int,
        required=True,
        help='Number of devices to generate'
    )

    # Optional arguments with randomized defaults
    parser.add_argument(
        '-o', '--output',
        type=str,
        default='netlist.cir',
        help='Output file path (default: netlist.cir)'
    )

    parser.add_argument(
        '--naming',
        choices=['numeric', 'alphabetic', 'mixed', 'random'],
        default='random',
        help='Component naming convention (default: random)'
    )

    parser.add_argument(
        '--format',
        choices=['single', 'multi_plus', 'multi_backslash', 'tabular', 'compact', 'traditional', 'mixed'],
        default='multi_plus',
        help='Line formatting style (default: multi_plus)'
    )

    parser.add_argument(
        '--style',
        choices=['compact', 'standard', 'verbose'],
        default='verbose',
        help='Writing style (default: verbose)'
    )

    parser.add_argument(
        '--random-comments',
        action='store_true',
        help='Randomize whether to include comments'
    )

    parser.add_argument(
        '--no-comments',
        action='store_true',
        help='Disable explanatory comments'
    )

    parser.add_argument(
        '--no-analysis',
        action='store_true',
        help='Disable analysis commands'
    )

    parser.add_argument(
        '--seed',
        type=int,
        help='Random seed for reproducible generation'
    )

    parser.add_argument(
        '--run-ngspice',
        action='store_true',
        help='Run ngspice simulation after generating netlist'
    )

    parser.add_argument(
        '--analysis-type',
        choices=['op', 'ac', 'tran', 'dc', 'dc_tran'],
        default='dc_tran',
        help='Type of analysis to run (default: dc_tran)'
    )

    return parser


def select_random_device_types(num_types: int, seed: Optional[int] = None) -> List[DeviceType]:
    """Select random device types.

    Args:
        num_types: Number of device types to select.
        seed: Random seed for reproducible selection.

    Returns:
        List of randomly selected device types.
    """
    if seed is not None:
        random.seed(seed)

    all_device_types = list(DeviceType)
    return random.sample(all_device_types, num_types)


def check_ngspice_available() -> bool:
    """Check if ngspice is available on the system.

    Returns:
        True if ngspice is found, False otherwise.
    """
    try:
        result = subprocess.run(
            ['ngspice', '--version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.SubprocessError):
        return False


def run_ngspice_simulation(netlist_path: Path, analysis_type: str) -> bool:
    """Run ngspice simulation on the generated netlist.

    Args:
        netlist_path: Path to the netlist file
        analysis_type: Type of analysis to run

    Returns:
        True if simulation succeeded, False otherwise.
    """
    try:
        print(f"[INFO] Running ngspice {analysis_type.upper()} analysis...")

        # Create ngspice commands based on analysis type
        commands = []
        if analysis_type == 'op':
            commands = ['op\n', 'print all\n', 'quit\n']
        elif analysis_type == 'ac':
            commands = ['ac dec 10 1 1MEG\n', 'print vdb(out)\n', 'quit\n']
        elif analysis_type == 'tran':
            commands = ['tran 1u 10m\n', 'print v(out)\n', 'quit\n']
        elif analysis_type == 'dc':
            commands = ['dc V1 0 10 0.1\n', 'print v(out)\n', 'quit\n']
        elif analysis_type == 'dc_tran':
            # Run both DC and TRAN analyses (skip AC as requested)
            commands = [
                'dc V1 0 5 0.5\n', 'print v(out)\n',
                'tran 1u 5m\n', 'print v(out)\n',
                'quit\n'
            ]

        # Run ngspice with the commands
        process = subprocess.Popen(
            ['ngspice', '-b', str(netlist_path)],  # -b for batch mode
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        # Send commands to ngspice
        stdout, stderr = process.communicate(''.join(commands), timeout=30)

        if process.returncode == 0:
            print("[OK] Ngspice simulation completed successfully")
            print("\n" + "="*50)
            print("NGSPICE SIMULATION RESULTS")
            print("="*50)

            # Parse and display key results
            lines = stdout.split('\n')
            result_lines = []

            for line in lines:
                # Look for result output (typically after analysis commands)
                if any(keyword in line for keyword in ['Values:', 'Index', 'v(', 'i(', 'Node', 'Branch', 'V(', 'I(']):
                    result_lines.append(line)
                    if len(result_lines) > 15:  # Limit output
                        break

            if result_lines:
                for line in result_lines:
                    print(line)
            else:
                print("Simulation completed successfully.")
                print("Use ngspice interactively for detailed plotting: ngspice netlist.cir")

            print("="*50)
            return True
        else:
            print(f"[ERROR] Ngspice simulation failed (exit code: {process.returncode})")
            if stderr:
                print("Error details:")
                print(stderr[:300])  # Limit error output
            return False

    except subprocess.TimeoutExpired:
        print("[ERROR] Ngspice simulation timed out (30s limit)")
        return False
    except Exception as e:
        print(f"[ERROR] Failed to run ngspice: {e}")
        return False


def main() -> None:
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    try:
        # Parse device types
        if args.num_types is not None:
            # Select random device types
            device_types = select_random_device_types(args.num_types, args.seed)
        else:
            # Parse specified device types
            device_types = parse_device_types(args.devices)

        # Ensure sources are present for ngspice compatibility
        device_types = ensure_sources_for_ngspice(device_types)

        # Validate num_devices
        if args.num_devices < 1:
            parser.error("Number of devices must be at least 1")

        # Handle randomized comments
        if args.random_comments:
            include_comments = random.choice([True, False])
            if args.seed is not None:
                random.seed(args.seed)  # Reset seed after randomization
        else:
            include_comments = not args.no_comments

        # Create configuration
        config = NetlistConfig(
            device_types=device_types,
            num_devices=args.num_devices,
            naming_convention=NamingConvention(args.naming),
            line_format=LineFormat(args.format),
            writing_style=WritingStyle(args.style),
            include_comments=include_comments,
            include_analysis=not args.no_analysis,
            analysis_type=args.analysis_type,
            seed=args.seed
        )

        # Generate netlist
        generator = RandomNetlistGenerator(config)
        netlist = generator.generate_netlist()

        # Write to file
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(netlist)

        comment_status = "with" if include_comments else "without"
        print(f"[OK] Generated netlist with {args.num_devices} devices")
        print(f"  Device types: {', '.join(dt.value for dt in device_types)}")
        print(f"  Style: {args.style}, Format: {args.format}, Naming: {args.naming}")
        print(f"  Comments: {comment_status}")
        print(f"  Output file: {output_path.absolute()}")
        print(f"  Lines: {len(netlist.splitlines())}")

        # Run ngspice simulation if requested
        if args.run_ngspice:
            print()  # Add blank line
            if check_ngspice_available():
                success = run_ngspice_simulation(output_path, args.analysis_type)
                if not success:
                    print("[WARNING] Netlist generated successfully but simulation failed")
                    print("You can run ngspice manually: ngspice netlist.cir")
            else:
                print("[WARNING] ngspice not found on system")
                print("Install ngspice to run simulations:")
                print("  Ubuntu/Debian: sudo apt install ngspice")
                print("  macOS: brew install ngspice")
                print("  Windows: Download from ngspice website")
                print(f"You can still use the generated netlist: {output_path}")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
