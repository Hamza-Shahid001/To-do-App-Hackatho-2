#!/usr/bin/env python
"""
Quick verification script to check if the testing suite is properly set up.
Run this before running the actual tests to ensure everything is configured.
"""
import sys
from pathlib import Path


def check_file_exists(filepath: str, description: str) -> bool:
    """Check if a file exists."""
    path = Path(filepath)
    if path.exists():
        print(f"[OK] {description}: {filepath}")
        return True
    else:
        print(f"[FAIL] {description} MISSING: {filepath}")
        return False


def check_directory_exists(dirpath: str, description: str) -> bool:
    """Check if a directory exists."""
    path = Path(dirpath)
    if path.exists() and path.is_dir():
        print(f"[OK] {description}: {dirpath}")
        return True
    else:
        print(f"[FAIL] {description} MISSING: {dirpath}")
        return False


def count_test_files() -> int:
    """Count test files in tests directory."""
    tests_dir = Path("tests")
    if not tests_dir.exists():
        return 0
    test_files = list(tests_dir.glob("test_*.py"))
    return len(test_files)


def verify_imports():
    """Verify that required packages can be imported."""
    packages = [
        ("pytest", "pytest"),
        ("fastapi.testclient", "FastAPI TestClient"),
        ("sqlmodel", "SQLModel"),
        ("httpx", "HTTPX"),
    ]

    all_ok = True
    for package, name in packages:
        try:
            __import__(package)
            print(f"[OK] {name} installed")
        except ImportError:
            print(f"[FAIL] {name} NOT installed")
            all_ok = False

    return all_ok


def main():
    """Main verification function."""
    print("="*60)
    print("Backend Testing Suite - Verification")
    print("="*60)
    print()

    all_checks_passed = True

    # Check test directory
    print("Checking Test Directory Structure...")
    print("-"*60)
    checks = [
        check_directory_exists("tests", "Tests directory"),
        check_file_exists("tests/__init__.py", "Tests package init"),
        check_file_exists("tests/conftest.py", "Test configuration"),
        check_file_exists("tests/test_auth.py", "Authentication tests"),
        check_file_exists("tests/test_todos.py", "Todos tests"),
        check_file_exists("tests/test_users.py", "Users tests"),
        check_file_exists("tests/test_database.py", "Database tests"),
        check_file_exists("tests/test_error_handling.py", "Error handling tests"),
        check_file_exists("tests/README.md", "Test documentation"),
    ]
    all_checks_passed = all_checks_passed and all(checks)
    print()

    # Check configuration files
    print("Checking Configuration Files...")
    print("-"*60)
    checks = [
        check_file_exists("pytest.ini", "Pytest configuration"),
        check_file_exists("run_tests.py", "Test runner script"),
        check_file_exists("requirements.txt", "Requirements file"),
    ]
    all_checks_passed = all_checks_passed and all(checks)
    print()

    # Count test files
    print("Counting Test Files...")
    print("-"*60)
    test_count = count_test_files()
    if test_count >= 5:
        print(f"[OK] Found {test_count} test files")
    else:
        print(f"[FAIL] Only found {test_count} test files (expected 5+)")
        all_checks_passed = False
    print()

    # Check dependencies
    print("Checking Dependencies...")
    print("-"*60)
    deps_ok = verify_imports()
    all_checks_passed = all_checks_passed and deps_ok
    print()

    # Final summary
    print("="*60)
    if all_checks_passed:
        print("[SUCCESS] All checks passed! Testing suite is ready.")
        print()
        print("Next steps:")
        print("  1. Run tests: python run_tests.py all")
        print("  2. View coverage: python run_tests.py coverage")
        print("  3. Read docs: tests/README.md")
        return 0
    else:
        print("[FAILED] Some checks failed. Please fix the issues above.")
        print()
        print("To install dependencies:")
        print("  pip install -r requirements.txt")
        return 1


if __name__ == "__main__":
    sys.exit(main())
