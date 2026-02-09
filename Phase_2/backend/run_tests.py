#!/usr/bin/env python
"""
Test runner script for the Todo API backend.
Provides convenient commands for running different test suites.
"""
import sys
import subprocess
from pathlib import Path


def run_command(cmd: list[str]) -> int:
    """Run a command and return the exit code."""
    print(f"\n{'='*60}")
    print(f"Running: {' '.join(cmd)}")
    print(f"{'='*60}\n")
    result = subprocess.run(cmd)
    return result.returncode


def run_all_tests():
    """Run all tests with coverage."""
    return run_command([
        "pytest",
        "tests/",
        "-v",
        "--cov=app",
        "--cov-report=term-missing",
        "--cov-report=html"
    ])


def run_unit_tests():
    """Run only unit tests."""
    return run_command([
        "pytest",
        "tests/",
        "-v",
        "-m", "unit"
    ])


def run_integration_tests():
    """Run only integration tests."""
    return run_command([
        "pytest",
        "tests/",
        "-v",
        "-m", "integration"
    ])


def run_auth_tests():
    """Run authentication tests."""
    return run_command([
        "pytest",
        "tests/test_auth.py",
        "-v"
    ])


def run_todos_tests():
    """Run todos endpoint tests."""
    return run_command([
        "pytest",
        "tests/test_todos.py",
        "-v"
    ])


def run_fast_tests():
    """Run fast tests (exclude slow tests)."""
    return run_command([
        "pytest",
        "tests/",
        "-v",
        "-m", "not slow"
    ])


def run_coverage_report():
    """Generate and open coverage report."""
    run_command([
        "pytest",
        "tests/",
        "--cov=app",
        "--cov-report=html"
    ])

    # Try to open the coverage report
    coverage_file = Path("htmlcov/index.html")
    if coverage_file.exists():
        print(f"\nCoverage report generated at: {coverage_file.absolute()}")
        print("Open it in your browser to view detailed coverage.")

    return 0


def print_usage():
    """Print usage information."""
    print("""
Todo API Test Runner
====================

Usage: python run_tests.py [command]

Commands:
  all           Run all tests with coverage (default)
  unit          Run only unit tests
  integration   Run only integration tests
  auth          Run authentication tests
  todos         Run todos endpoint tests
  fast          Run fast tests (exclude slow tests)
  coverage      Generate HTML coverage report
  help          Show this help message

Examples:
  python run_tests.py all
  python run_tests.py auth
  python run_tests.py coverage

For more pytest options, run pytest directly:
  pytest tests/ -v --cov=app
    """)


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        command = "all"
    else:
        command = sys.argv[1].lower()

    commands = {
        "all": run_all_tests,
        "unit": run_unit_tests,
        "integration": run_integration_tests,
        "auth": run_auth_tests,
        "todos": run_todos_tests,
        "fast": run_fast_tests,
        "coverage": run_coverage_report,
        "help": lambda: (print_usage(), 0)[1],
    }

    if command not in commands:
        print(f"Unknown command: {command}")
        print_usage()
        return 1

    exit_code = commands[command]()

    if exit_code == 0:
        print(f"\n✓ Tests completed successfully!")
    else:
        print(f"\n✗ Tests failed with exit code {exit_code}")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
