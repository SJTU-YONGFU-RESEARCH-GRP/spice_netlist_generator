# Quality Checks for SPICE Netlist Generator

This document explains how to run quality checks before committing code to ensure it meets the project's standards.

## Quick Start

### For Linux/macOS/WSL:
```bash
./check-quality.sh
```

### For Windows:
```cmd
check-quality.bat
```

**First time setup:**
```bash
# Install all development dependencies
pip install -e ".[dev]"

# Install pre-commit hooks (optional, for git integration)
pre-commit install
```

## What the Scripts Check

The quality check scripts run the following checks in order:

1. **Pre-commit Hooks** - Runs all configured pre-commit hooks
2. **Ruff Linting** - Checks code style and catches potential issues
3. **Ruff Formatting** - Ensures code is properly formatted
4. **MyPy Type Checking** - Validates type annotations
5. **Bandit Security** - Scans for common security issues
6. **Test Coverage** - Runs tests with coverage reporting

## Script Features

- ✅ **Smart Detection**: Automatically detects missing tools and provides installation instructions
- ✅ **Clear Feedback**: Color-coded output with helpful error messages
- ✅ **Fail-Fast**: Stops on critical errors but continues checking other items
- ✅ **Cross-Platform**: Works on Windows, Linux, macOS, and WSL
- ✅ **Installation Tips**: Provides specific commands to fix missing dependencies

## Example Output

When tools are missing, the script provides helpful guidance:

```
🔍 Running Quality Checks for SPICE Netlist Generator
====================================================

1. Running pre-commit hooks...
⚠️  pre-commit not found. Install with: pip install pre-commit

2. Running Ruff linting checks...
⚠️  ruff not found. Install with: pip install ruff

3. Checking Ruff formatting...
⚠️  ruff not found (already noted above)

4. Running type checking with MyPy...
⚠️  mypy not found. Install with: pip install mypy

5. Running security checks with Bandit...
⚠️  bandit not found. Install with: pip install bandit[toml]

6. Running tests with coverage...
⚠️  pytest not found. Install with: pip install pytest pytest-cov

❌ 5 check(s) failed. Please fix the issues above before committing.
💡 Tip: Install missing tools with: pip install -e ".[dev]"
```

When all tools are available and checks pass:

```
🔍 Running Quality Checks for SPICE Netlist Generator
====================================================

1. Running pre-commit hooks...
✅ Pre-commit hooks passed

2. Running Ruff linting checks...
✅ Ruff linting passed

3. Checking Ruff formatting...
✅ Ruff formatting check passed

4. Running type checking with MyPy...
✅ MyPy type checking passed

5. Running security checks with Bandit...
✅ Bandit security check completed

6. Running tests with coverage...
✅ Tests passed with coverage

🎉 All quality checks passed! Your code is ready for commit.
💡 Tip: Run 'git add .' and 'git commit' when ready.
```

## Manual Commands

If you prefer to run checks individually:

```bash
# Run all pre-commit hooks
pre-commit run --all-files

# Check linting
ruff check src/ tests/

# Check formatting
ruff format --check src/ tests/

# Fix formatting issues
ruff format src/ tests/

# Type checking
python -m mypy src/ --ignore-missing-imports

# Security scanning
python -m bandit -r src/ -c pyproject.toml --exit-zero

# Run tests with coverage
python -m pytest --cov=netlist_generator --cov=main --cov-report=term-missing
```

## CI/CD Integration

These same checks run automatically in GitHub Actions when you:
- Push to main/develop branches
- Create pull requests
- Push tags

The CI/CD pipeline ensures all code meets quality standards before merging.

## Troubleshooting

### Pre-commit Issues
```bash
# Update pre-commit hooks
pre-commit autoupdate

# Clean pre-commit cache
pre-commit clean

# Install pre-commit hooks
pre-commit install
```

### Ruff Issues
```bash
# Fix linting issues automatically
ruff check --fix src/ tests/

# Fix formatting issues
ruff format src/ tests/
```

### Test Issues
```bash
# Run tests with verbose output
python -m pytest -v

# Run specific test file
python -m pytest tests/test_generator.py

# Run with coverage details
python -m pytest --cov=netlist_generator --cov-report=html
```

## Quality Standards

- **Linting**: Ruff with custom rules
- **Formatting**: Ruff format (Black-compatible)
- **Type Checking**: MyPy with strict settings
- **Security**: Bandit with custom excludes
- **Testing**: pytest with 80%+ coverage requirement
- **Imports**: Sorted with Ruff's isort integration

Run these checks before every commit to maintain code quality!
