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
    # Try python3 first, then python
    if command -v python3 &> /dev/null; then
        PYTHON_CMD="python3"
    elif command -v python &> /dev/null; then
        PYTHON_CMD="python"
    else
        print_error "Python 3 is not installed or not in PATH"
        exit 1
    fi

    # Export for use in other functions
    export PYTHON_CMD

    # Check Python version
    PYTHON_VERSION=$($PYTHON_CMD -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
    if $PYTHON_CMD -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'; then
        print_success "Python $PYTHON_VERSION detected"
    else
        print_warning "Python $PYTHON_VERSION detected. Python 3.10+ recommended"
    fi
}

# Check if required files exist
check_files() {
    local required_files=("src/main.py" "src/netlist_generator/generator.py" "src/netlist_generator/__init__.py" "src/__init__.py")

    for file in "${required_files[@]}"; do
        if [[ ! -f "$file" ]]; then
            print_error "Required file not found: $file"
            exit 1
        fi
    done

    print_success "All required files found"
}

# Install dependencies if needed
install_dependencies() {
    if [[ ! -f "pyproject.toml" ]]; then
        print_warning "pyproject.toml not found, assuming dependencies are installed"
        return
    fi

    if command -v pip &> /dev/null; then
        print_info "Checking/installing dependencies..."

        # Check if package is already installed
        if pip show spice-netlist-generator &> /dev/null; then
            print_info "Package already installed"
        else
            if pip install -e . &> /dev/null; then
                print_success "Dependencies installed successfully"
            else
                print_error "Failed to install dependencies"
                exit 1
            fi
        fi
    elif command -v pip3 &> /dev/null; then
        print_info "Checking/installing dependencies with pip3..."

        if pip3 show spice-netlist-generator &> /dev/null; then
            print_info "Package already installed"
        else
            if pip3 install -e . &> /dev/null; then
                print_success "Dependencies installed successfully"
            else
                print_error "Failed to install dependencies"
                exit 1
            fi
        fi
    else
        print_warning "Neither pip nor pip3 found, assuming dependencies are installed"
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
    test        Run the test suite
    install     Install dependencies only
    check       Check system requirements
    lint        Run code linting
    format      Format code with ruff
    typecheck   Run type checking with mypy
    quality     Run all quality checks (lint + format + typecheck)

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

# Run tests
run_tests() {
    print_info "Running test suite..."

    # Ensure PYTHON_CMD is set
    if [[ -z "$PYTHON_CMD" ]]; then
        check_python > /dev/null 2>&1
    fi

    if $PYTHON_CMD -c "import pytest" &> /dev/null; then
        if PYTHONPATH="$(pwd)/src:$PYTHONPATH" $PYTHON_CMD -m pytest tests/ -v; then
            print_success "All tests passed"
        else
            print_error "Some tests failed"
            return 1
        fi
    else
        print_error "pytest not found. Install with: pip install pytest"
        return 1
    fi
}

# Install dependencies only
install_only() {
    print_info "Installing dependencies only..."
    check_python
    check_files
    install_dependencies
    print_success "Installation completed"
}

# Check system requirements
check_system() {
    print_info "Checking system requirements..."

    check_python
    check_files

    # Check for optional dependencies
    local missing_deps=()

    if ! $PYTHON_CMD -c "import pytest" &> /dev/null; then
        missing_deps+=("pytest (for testing)")
    fi

    if ! $PYTHON_CMD -c "import ruff" &> /dev/null; then
        missing_deps+=("ruff (for linting)")
    fi

    if ! $PYTHON_CMD -c "import mypy" &> /dev/null; then
        missing_deps+=("mypy (for type checking)")
    fi

    if ! command -v ngspice &> /dev/null; then
        missing_deps+=("ngspice (for simulation)")
    fi

    if [[ ${#missing_deps[@]} -gt 0 ]]; then
        print_warning "Optional dependencies not found:"
        for dep in "${missing_deps[@]}"; do
            echo "  - $dep"
        done
        echo
        print_info "Install optional dependencies with: pip install -e \".[dev]\""
    else
        print_success "All optional dependencies found"
    fi

    print_success "System check completed"
}

# Lint code
lint_code() {
    print_info "Running code linting..."

    # Ensure PYTHON_CMD is set
    if [[ -z "$PYTHON_CMD" ]]; then
        check_python > /dev/null 2>&1
    fi

    if $PYTHON_CMD -c "import ruff" &> /dev/null; then
        if $PYTHON_CMD -m ruff check src/ tests/; then
            print_success "Linting passed"
        else
            print_error "Linting failed"
            return 1
        fi
    else
        print_error "ruff not found. Install with: pip install ruff"
        return 1
    fi
}

# Format code
format_code() {
    print_info "Formatting code..."

    # Ensure PYTHON_CMD is set
    if [[ -z "$PYTHON_CMD" ]]; then
        check_python > /dev/null 2>&1
    fi

    if $PYTHON_CMD -c "import ruff" &> /dev/null; then
        if $PYTHON_CMD -m ruff format src/ tests/; then
            print_success "Code formatted successfully"
        else
            print_error "Code formatting failed"
            return 1
        fi
    else
        print_error "ruff not found. Install with: pip install ruff"
        return 1
    fi
}

# Type check
type_check() {
    print_info "Running type checking..."

    # Ensure PYTHON_CMD is set
    if [[ -z "$PYTHON_CMD" ]]; then
        check_python > /dev/null 2>&1
    fi

    if $PYTHON_CMD -c "import mypy" &> /dev/null; then
        if $PYTHON_CMD -m mypy src/; then
            print_success "Type checking passed"
        else
            print_error "Type checking failed"
            return 1
        fi
    else
        print_error "mypy not found. Install with: pip install mypy"
        return 1
    fi
}

# Run all quality checks
run_quality_checks() {
    print_info "Running all quality checks..."

    local failed=0

    if ! lint_code; then
        failed=1
    fi

    if ! format_code; then
        failed=1
    fi

    if ! type_check; then
        failed=1
    fi

    if [ $failed -eq 0 ]; then
        print_success "All quality checks passed"
    else
        print_error "Some quality checks failed"
        return 1
    fi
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
        test)
            run_tests
            exit $?
            ;;
        install)
            install_only
            exit $?
            ;;
        check)
            check_system
            exit $?
            ;;
        lint)
            lint_code
            exit $?
            ;;
        format)
            format_code
            exit $?
            ;;
        typecheck)
            type_check
            exit $?
            ;;
        quality)
            run_quality_checks
            exit $?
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

    if $PYTHON_CMD src/main.py "$@"; then
        print_success "Netlist generation completed successfully"
    else
        print_error "Netlist generation failed"
        exit 1
    fi
}

# Run main function with all arguments
main "$@"
