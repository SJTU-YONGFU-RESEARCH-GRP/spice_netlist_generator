#!/bin/bash
# Random SPICE Netlist Generator Runner
# This script provides easy execution of the SPICE netlist generator

set -e  # Exit on any error

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[OK]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Python 3 is available
check_python() {
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed or not in PATH"
        exit 1
    fi

    # Check Python version
    PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
    if python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'; then
        print_success "Python $PYTHON_VERSION detected"
    else
        print_warning "Python $PYTHON_VERSION detected. Python 3.10+ recommended"
    fi
}

# Check if required files exist
check_files() {
    if [[ ! -f "src/main.py" ]]; then
        print_error "src/main.py not found"
        exit 1
    fi

    if [[ ! -f "src/netlist_generator/generator.py" ]]; then
        print_error "src/netlist_generator/generator.py not found"
        exit 1
    fi

    print_success "Required files found"
}

# Install dependencies if needed
install_dependencies() {
    if [[ ! -f "pyproject.toml" ]]; then
        print_warning "pyproject.toml not found, assuming dependencies are installed"
        return
    fi

    if command -v pip &> /dev/null; then
        print_info "Installing/updating dependencies..."
        pip install -e . &> /dev/null
        print_success "Dependencies installed"
    else
        print_warning "pip not found, assuming dependencies are installed"
    fi
}

# Show usage information
show_usage() {
    cat << EOF
Random SPICE Netlist Generator (ngspice compatible)

USAGE:
    $0 [OPTIONS] [COMMAND]

COMMANDS:
    generate    Generate a random netlist (default if no command given)
    help        Show this help message
    examples    Show usage examples

OPTIONS:
    -t, --num-types NUM       Number of random device types (1-8)
    -d, --devices TYPES       Comma-separated device types
    -n, --num-devices NUM     Number of devices (required)
    -o, --output FILE         Output file (default: netlist.cir)
    --naming CONVENTION       Naming convention: numeric, alphabetic, mixed, random (default: random)
    --format STYLE           Line format: single, multi_plus, multi_backslash, tabular, compact, traditional, mixed (default: multi_plus)
    --style STYLE            Writing style: compact, standard, verbose (default: verbose)
    --random-comments        Randomize comments on/off
    --no-comments            Disable comments
    --no-analysis            Disable analysis commands
    --run-ngspice            Run ngspice simulation after generating netlist
    --analysis-type TYPE     Analysis type: op, ac, tran, dc, dc_tran (default: dc_tran)
    --seed NUM               Random seed for reproducible results

DEVICE TYPES:
    r, resistor     - Resistor
    c, capacitor    - Capacitor
    l, inductor     - Inductor
    v, voltage      - Voltage source
    i, current      - Current source
    d, diode        - Diode
    q, bjt          - BJT transistor
    m, mosfet       - MOSFET transistor

EXAMPLES:
    $0 -t 3 -n 10                           # Quick random netlist (+ sources auto-added)
    $0 -d r,c,v -n 10                       # Custom device types with sources
    $0 -t 4 -n 15 --run-ngspice             # Generate and run ngspice simulation
    $0 --devices r,c,d,q -n 20 --run-ngspice --analysis-type ac
    $0 -d r,c,l,v,i,d,q,m -n 50 --style verbose --run-ngspice --analysis-type tran

NOTE: Voltage/current sources, SPICE model definitions, and realistic MOSFET W/L parameters are automatically added for ngspice compatibility.

EOF
}

# Show examples
show_examples() {
    cat << EOF
Random SPICE Netlist Generator - Examples

1. Simple RC circuit with voltage source:
   $0 -d r,c,v -n 5 -o rc_circuit.cir

2. Digital circuit with MOSFETs:
   $0 -d m,v -n 8 --naming alphabetic -o digital.cir

3. Complex analog circuit:
   $0 -d r,c,l,v,i,d,q -n 15 --style verbose --format multi_plus -o analog.cir

4. Reproducible generation (same seed always produces same circuit):
   $0 -d r,c,v -n 10 --seed 42 -o reproducible.cir

5. Educational format with comments:
   $0 -d r,c,d,q -n 8 --style verbose --comments -o educational.cir

6. Compact format for minimal file size:
   $0 -d r,c,v -n 20 --style compact --no-comments --format single -o compact.cir

EOF
}

# Main execution
main() {
    # Parse command - if first arg starts with -, it's an option, so default to generate
    if [[ "${1:-}" == -* ]]; then
        COMMAND="generate"
    else
        COMMAND="${1:-generate}"
        shift || true
    fi

    case "$COMMAND" in
        help|--help|-h)
            show_usage
            exit 0
            ;;
        examples)
            show_examples
            exit 0
            ;;
        generate|"")
            # Continue with generation
            ;;
        *)
            print_error "Unknown command: $COMMAND"
            echo "Run '$0 help' for usage information"
            exit 1
            ;;
    esac

    print_info "Random SPICE Netlist Generator (ngspice compatible)"
    echo

    # Pre-flight checks
    check_python
    check_files
    install_dependencies
    echo

    # Run the generator
    print_info "Starting netlist generation..."

    if python3 src/main.py "$@"; then
        print_success "Netlist generation completed successfully"
    else
        print_error "Netlist generation failed"
        exit 1
    fi
}

# Run main function with all arguments
main "$@"
