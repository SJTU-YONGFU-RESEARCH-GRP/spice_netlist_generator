# Random SPICE Netlist Generator

[![Python Version](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![CI](https://github.com/SJTU-YONGFU-RESEARCH-GRP/spice_netlist_generator/actions/workflows/tests.yml/badge.svg)](https://github.com/SJTU-YONGFU-RESEARCH-GRP/spice_netlist_generator/actions/workflows/tests.yml)
[![Code Quality](https://github.com/SJTU-YONGFU-RESEARCH-GRP/spice_netlist_generator/actions/workflows/code-quality.yml/badge.svg)](https://github.com/SJTU-YONGFU-RESEARCH-GRP/spice_netlist_generator/actions/workflows/code-quality.yml)
[![Security](https://github.com/SJTU-YONGFU-RESEARCH-GRP/spice_netlist_generator/actions/workflows/security.yml/badge.svg)](https://github.com/SJTU-YONGFU-RESEARCH-GRP/spice_netlist_generator/actions/workflows/security.yml)
[![codecov](https://codecov.io/gh/SJTU-YONGFU-RESEARCH-GRP/spice_netlist_generator/branch/main/graph/badge.svg)](https://codecov.io/gh/SJTU-YONGFU-RESEARCH-GRP/spice_netlist_generator)
[![Code Style: Ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/charliermarsh/ruff)
[![Type Checking: Mypy](https://img.shields.io/badge/type%20checking-mypy-blue.svg)](https://mypy-lang.org/)

A Python CLI tool for generating random SPICE (Simulation Program with Integrated Circuits Emphasis) netlists with configurable device types, connectivity guarantees, and ngspice simulation integration.

## Features

- **Random Circuit Generation**: Creates connected circuits with guaranteed connectivity using graph-based algorithms
- **Complete Device Support**: 8 device types - resistors, capacitors, inductors, voltage/current sources, diodes, BJTs, and MOSFETs
- **Ngspice Integration**: Built-in ngspice simulation with automatic model definitions and analysis commands
- **Realistic Device Parameters**: MOSFETs include W/L dimensions and optional area/perimeter parameters (AD/AS/PD/PS)
- **Automatic Model Inclusion**: Standard SPICE models for diodes, BJTs, and MOSFETs (NMOS/PMOS)
- **Flexible Naming Conventions**: Numeric (R1, C2), alphabetic (Ra, Cb), mixed (1a, 2b), or random naming
- **Comprehensive Line Formats**: Single-line, multi-line (+/\\ continuation), tabular columns, compact, traditional SPICE style, mixed
- **Writing Styles**: Compact, standard, or verbose formatting with detailed comments
- **Connectivity Guarantee**: Advanced graph-based connectivity ensures all circuits are properly connected, with special handling for inductors to prevent singular matrix errors
- **Reproducible Generation**: Optional random seed for consistent, repeatable results
- **CLI Interface**: Comprehensive command-line interface with extensive customization options

## Installation

```bash
# Clone the repository
git clone https://github.com/SJTU-YONGFU-RESEARCH-GRP/spice_netlist_generator.git
cd spice_netlist_generator

# Install in development mode
pip install -e .

# For development with all optional dependencies
pip install -e ".[dev]"
```

**Requirements:**
- Python 3.10+
- ngspice (optional, for simulation features)

**Development Requirements:**
- pytest (testing)
- ruff (linting and formatting)
- mypy (type checking)

## Quick Start

```python
from netlist_generator.generator import RandomNetlistGenerator, NetlistConfig, DeviceType

# Create a configuration
config = NetlistConfig(
    device_types=[DeviceType.RESISTOR, DeviceType.CAPACITOR, DeviceType.VOLTAGE_SOURCE],
    num_devices=5,
    seed=42  # For reproducible results
)

# Create generator
generator = RandomNetlistGenerator(config)

# Generate a random netlist
netlist = generator.generate_netlist()

print(netlist)
```

**Command Line Usage:**

```bash
# Quick random netlist with 3 device types and 10 devices
python src/main.py -t 3 -n 10

# Custom device types with voltage source
python src/main.py -d r,c,v -n 10 -o my_circuit.cir

# Generate and run ngspice simulation (default dc_tran analysis)
python src/main.py -d r,c,l,v,i,d,q,m -n 15 --run-ngspice
```

## Ngspice Integration

The generator includes built-in ngspice simulation capabilities with automatic analysis execution and result display.

### Automated Simulation

```bash
# Generate and simulate with default OP analysis
python src/main.py -t 3 -n 10 --run-ngspice

# Run AC small-signal analysis
python src/main.py -d r,c,l,v -n 15 --run-ngspice --analysis-type ac

# Run transient time-domain analysis
python src/main.py -t 4 -n 20 --run-ngspice --analysis-type tran

# Run DC sweep analysis
python src/main.py -d r,c,v -n 10 --run-ngspice --analysis-type dc
```

### Analysis Types

- **dc_tran** (default): Combined DC sweep and transient analysis for comprehensive circuit testing
- **op**: Operating point analysis - finds DC operating points and displays all node voltages/currents
- **ac**: AC small-signal analysis - frequency sweep from 1Hz to 1MHz with decade spacing
- **tran**: Transient analysis - time-domain simulation from 0 to 10ms with 1µs steps
- **dc**: DC sweep analysis - voltage source V1 sweep from 0V to 10V

### Installation

To use ngspice simulation features:

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ngspice
```

**macOS:**
```bash
brew install ngspice
```

**Windows:**
Download from the [ngspice website](http://ngspice.sourceforge.net/)

### Interactive Usage

After generating a netlist, you can also run ngspice interactively:

```bash
# Generate a netlist
python src/main.py -t 3 -n 10 -o my_circuit.cir

# Run ngspice interactively on the generated netlist
ngspice my_circuit.cir

# Inside ngspice, you can run commands like:
# op          # Operating point analysis
# ac dec 10 1 1MEG    # AC analysis
# tran 1u 10m         # Transient analysis
# plot v(out)         # Plot results
# quit                # Exit
```

## Command Line Usage

The package includes a comprehensive command-line interface. You can use either the Python script directly or the shell script wrapper.

### Basic Usage

```bash
# Quick random netlist (3 random device types, 10 devices)
python src/main.py -t 3 -n 10

# Specify exact device types
python src/main.py -d r,c,v -n 10 -o circuit.cir

# Use the shell script wrapper (Linux/macOS/Windows WSL)
./netlist_generator.sh -t 4 -n 15 --run-ngspice
```

### Advanced Options

```bash
# Generate with specific formatting and naming
python src/main.py -d r,c,l,v,i,d,q,m -n 20 \
    --naming alphabetic \
    --format multi_plus \
    --style verbose \
    --seed 42

# Disable comments and analysis commands
python src/main.py -d r,c,v -n 10 --no-comments --no-analysis

# Randomize comment inclusion
python src/main.py -d r,c,d,q -n 15 --random-comments
```

## Writing Styles

The generator supports three writing styles that control the level of detail and formatting in the generated netlists.

### Compact Style
Minimal formatting with essential information only:
```spice
* Random SPICE Netlist
Vbrn 0 1 SIN(0
+ 9.0 1524)               ; V device
Lbfo 1 0 2.1m                            ; L device
.OP
.END
```

### Standard Style
Balanced formatting with basic comments and analysis commands:
```spice
* Random SPICE Netlist
* Generated with 5 devices
* Device types: R, C, V
R1 0 1 1k ; R device
C1 1 0 1u ; C device
V1 0 1 DC 5 ; V device
.OP
.AC DEC 10 1 1MEG
.TRAN 1u 10m
.END
```

### Verbose Style
Detailed formatting with extensive comments and explanations:
```spice
* Random SPICE Netlist
* Generated with 5 devices
* Device types: R, C, V
* Naming: numeric
* Format: multi_plus
R1       0        1        1k       ; R device
C1       1        0        1u       ; C device
V1       0        1        DC 5     ; V device
* Analysis Commands
* .OP performs a DC operating point analysis
.OP
* .AC performs AC small-signal analysis
.AC DEC 10 1 1MEG
* .TRAN performs transient analysis
.TRAN 1u 10m
.END
```

## Line Formats

The generator supports 7 different line formatting styles that control how SPICE netlist lines are structured:

### Single Line
```spice
Vbrn 0 1 SIN(0 9.0 1524) ; V device
Lbfo 1 0 2.1m ; L device
```

### Multi-Line Plus (SPICE Standard)
```spice
Vbrn 0 1 SIN(0
+ 9.0 1524)               ; V device
Lbfo 1 0 2.1m                            ; L device
```

### Multi-Line Backslash
```spice
Vbrn 0 1 SIN(0 \
  9.0 1524)               ; V device
Lbfo 1 0 2.1m                            ; L device
```

### Tabular (Fixed Width)
```spice
Vbrn    0 1 SIN(0 9.0 1524) ; V device
Lbfo    1 0 2.1m           ; L device
```

### Compact (Minimal Spaces)
```spice
Vbrn 0 1 SIN(0 9.0 1524) ; V device
Lbfo 1 0 2.1m ; L device
```

### Traditional (SPICE Indentation)
```spice
     Vbrn 0 1 SIN(0 9.0 1524) ; V device
     Lbfo 1 0 2.1m ; L device
```

### Mixed (Random Single/Multi-Line)
```spice
Vbrn 0 1 SIN(0
+ 9.0 1524)               ; V device
Lbfo 1 0 2.1m                            ; L device
```

## Examples

Generate various types of random circuits:

```bash
# Simple RC circuit
python src/main.py -d r,c,v -n 5 -o rc_circuit.cir

# Complex analog circuit with all device types
python src/main.py -d r,c,l,v,i,d,q,m -n 15 --style verbose

# Digital circuit with MOSFETs
python src/main.py -d m,v -n 8 --naming alphabetic -o digital.cir

# Reproducible circuit generation
python src/main.py -d r,c,d,q -n 10 --seed 42 -o reproducible.cir

# Generate with different line formats
python src/main.py -d r,c,v -n 8 --format tabular -o tabular.cir
python src/main.py -d r,c,v -n 8 --format compact -o compact.cir
python src/main.py -d r,c,v -n 8 --format traditional -o traditional.cir

# Generate with mixed analysis (DC sweep + transient)
python src/main.py -d r,c,l,v -n 12 --run-ngspice
```

## Configuration Options

The `NetlistConfig` dataclass supports the following options:

- `device_types`: List of device types to include (required)
- `num_devices`: Number of devices to generate (required)
- `naming_convention`: Component naming style - NUMERIC, ALPHABETIC, MIXED, or RANDOM (default: NUMERIC)
- `line_format`: Line formatting style - SINGLE_LINE, MULTI_LINE_PLUS, MULTI_LINE_BACKSLASH, TABULAR, COMPACT, TRADITIONAL, MIXED (default: SINGLE_LINE)
- `writing_style`: Overall formatting style - COMPACT, STANDARD, or VERBOSE (default: STANDARD)
- `include_comments`: Whether to include explanatory comments (default: True)
- `include_analysis`: Whether to include analysis commands (.OP, .AC, .TRAN) (default: True)
- `analysis_type`: Type of analysis commands to include - op, ac, tran, dc, dc_tran (default: dc_tran)
- `seed`: Random seed for reproducible generation (optional)

## Project Structure

```
spice_netlist_parser/
├── src/
│   ├── __init__.py
│   ├── main.py                     # CLI entry point
│   └── netlist_generator/
│       ├── __init__.py
│       └── generator.py            # Core generator logic
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_generator.py
│   ├── test_main.py
│   └── test_main.py.backup
├── examples/
│   ├── 100.sp
│   ├── 1k.sp
│   ├── 10k.sp
│   ├── 100k.sp
│   └── 1m.sp
├── dist/
│   ├── spice_netlist_generator-1.0.0-py3-none-any.whl
│   └── spice_netlist_generator-1.0.0.tar.gz
├── htmlcov/                        # HTML coverage reports
├── pyproject.toml                   # Project configuration
├── netlist_generator.sh             # Shell script wrapper
├── test.cir                         # Example generated netlist
├── coverage.xml                     # Coverage report
├── LICENSE
└── README.md
```

## SPICE Simulation

Generated netlists can be simulated using various SPICE simulators:

- **LTspice**: Free Windows-based SPICE simulator with schematic capture
- **ngspice**: Open-source command-line SPICE simulator
- **PSpice**: Commercial SPICE simulator from Cadence
- **HSPICE**: High-performance commercial SPICE simulator

## Development

### Project Setup
```bash
# Install in development mode
pip install -e .

# Install development dependencies (if available)
pip install -e ".[dev]"
```

### Testing
```bash
# Run tests (when test suite is available)
pytest

# Run tests with coverage
pytest --cov=src --cov-report=html
```

### Code Quality
```bash
# Format code with ruff
ruff format src/

# Check code quality and style
ruff check src/

# Type checking
mypy src/

# Run tests with coverage
pytest --cov=src --cov-report=html
```

### CI/CD

The project uses GitHub Actions for comprehensive continuous integration:

#### **Workflows**
- **Tests** (`tests.yml`): Multi-version testing (3.10, 3.11, 3.12) with coverage
- **Code Quality** (`code-quality.yml`): Linting, formatting, type checking, and pre-commit hooks
- **Security** (`security.yml`): Weekly security scanning with Bandit and Safety
- **Release** (`release.yml`): Automated PyPI publishing on version tags

#### **Quality Gates**
- **Linting**: Ruff for code style and quality
- **Formatting**: Automated code formatting checks
- **Type Checking**: MyPy for static type analysis
- **Testing**: Pytest with 80%+ coverage requirement
- **Security**: Bandit security linting and dependency vulnerability checks
- **Import Checks**: Verification that all imports work correctly

#### **Local Development**
```bash
# Install development dependencies
pip install -e ".[dev]"

# Run pre-commit hooks locally
pre-commit install
pre-commit run --all-files

# Run the full CI pipeline locally
./netlist_generator.sh test

# Run all quality checks
./netlist_generator.sh quality

# Or run individual components
./netlist_generator.sh lint      # Code linting
./netlist_generator.sh format    # Code formatting
./netlist_generator.sh typecheck # Type checking
pytest tests/                    # Run tests
ruff check src/                  # Manual linting
mypy src/                        # Manual type checking
bandit -r src/
```

#### **Automated Maintenance**
- **Dependabot**: Weekly dependency updates for pip and GitHub Actions
- **Security Scanning**: Weekly vulnerability checks
- **Code Coverage**: Automated reporting to Codecov

### Running the Generator
```bash
# From project root
python src/main.py [options]

# Using the shell script
./netlist_generator.sh [options]
```

## Contributing

1. Fork the repository: https://github.com/SJTU-YONGFU-RESEARCH-GRP/spice_netlist_generator
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Set up development environment:
   ```bash
   pip install -e ".[dev]"
   pre-commit install
   ```
4. Add tests for new functionality
5. Run quality checks:
   ```bash
   pre-commit run --all-files
   pytest tests/
   ```
6. Ensure all CI checks pass
7. Submit a pull request

### **Development Requirements**
- All code must pass CI checks (linting, tests, type checking)
- Maintain 80%+ test coverage
- Add type annotations for all new functions
- Include comprehensive docstrings
- Update documentation for API changes

## License

This project is licensed under the Creative Commons Attribution 4.0 International License - see the [LICENSE](LICENSE) file for details.

## Repository

- **GitHub**: https://github.com/SJTU-YONGFU-RESEARCH-GRP/spice_netlist_generator

## Acknowledgments

- SPICE was originally developed at UC Berkeley
- Thanks to the open-source SPICE community for continued development
- Built with modern Python practices and comprehensive type annotations
