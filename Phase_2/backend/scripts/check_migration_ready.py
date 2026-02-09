"""
Pre-Migration Checker
Verifies system is ready for PostgreSQL migration.
"""
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
import importlib.util


def check_mark(passed):
    """Return check mark or X."""
    return "[PASS]" if passed else "[FAIL]"


def check_python_version():
    """Check Python version is 3.8+."""
    version = sys.version_info
    passed = version.major == 3 and version.minor >= 8
    print(f"{check_mark(passed)} Python version: {version.major}.{version.minor}.{version.micro}")
    if not passed:
        print("     Required: Python 3.8 or higher")
    return passed


def check_dependencies():
    """Check required packages are installed."""
    print("\nChecking dependencies:")

    required = {
        'sqlmodel': 'SQLModel',
        'alembic': 'Alembic',
        'psycopg2': 'psycopg2-binary',
        'dotenv': 'python-dotenv',
        'fastapi': 'FastAPI'
    }

    all_passed = True
    for module, name in required.items():
        spec = importlib.util.find_spec(module)
        passed = spec is not None
        print(f"{check_mark(passed)} {name}")
        if not passed:
            print(f"     Install: pip install {name}")
            all_passed = False

    return all_passed


def check_env_file():
    """Check .env file exists."""
    env_file = Path(__file__).parent.parent / ".env"
    passed = env_file.exists()
    print(f"\n{check_mark(passed)} .env file exists")
    if not passed:
        print("     Create .env file from .env.example")
    return passed


def check_current_database():
    """Check current database configuration."""
    load_dotenv()
    db_url = os.getenv("DATABASE_URL")

    if not db_url:
        print(f"\n[FAIL] DATABASE_URL not set in .env")
        return False

    if "sqlite" in db_url.lower():
        print(f"\n[PASS] Current database: SQLite")
        print(f"     Location: {db_url}")
        print(f"     Status: Ready to migrate")
        return True
    elif "postgresql" in db_url.lower():
        print(f"\n[INFO] Current database: PostgreSQL")
        print(f"     Already using PostgreSQL")
        return "already_postgres"
    else:
        print(f"\n[WARN] Unknown database type: {db_url}")
        return False


def check_sqlite_file():
    """Check if SQLite database file exists."""
    db_file = Path(__file__).parent.parent / "todo_app.db"
    passed = db_file.exists()

    if passed:
        size = db_file.stat().st_size
        print(f"\n[PASS] SQLite database file exists")
        print(f"     Size: {size:,} bytes")
        print(f"     Location: {db_file}")
    else:
        print(f"\n[INFO] No SQLite database file found")
        print(f"     This is OK if starting fresh")

    return True  # Not a failure if missing


def check_alembic_config():
    """Check Alembic is configured."""
    alembic_ini = Path(__file__).parent.parent / "alembic.ini"
    alembic_dir = Path(__file__).parent.parent / "alembic"

    ini_exists = alembic_ini.exists()
    dir_exists = alembic_dir.exists()

    print(f"\n{check_mark(ini_exists)} alembic.ini exists")
    print(f"{check_mark(dir_exists)} alembic/ directory exists")

    if dir_exists:
        versions = list((alembic_dir / "versions").glob("*.py"))
        print(f"     Migrations found: {len(versions)}")

    return ini_exists and dir_exists


def check_scripts():
    """Check utility scripts exist."""
    scripts_dir = Path(__file__).parent

    required_scripts = [
        'db_utils.py',
        'migrate_to_postgres.py'
    ]

    print(f"\nChecking utility scripts:")
    all_passed = True
    for script in required_scripts:
        script_path = scripts_dir / script
        passed = script_path.exists()
        print(f"{check_mark(passed)} {script}")
        if not passed:
            all_passed = False

    return all_passed


def check_disk_space():
    """Check available disk space."""
    import shutil

    stats = shutil.disk_usage(Path(__file__).parent.parent)
    free_gb = stats.free / (1024**3)

    passed = free_gb > 1  # At least 1GB free
    print(f"\n{check_mark(passed)} Disk space: {free_gb:.2f} GB free")
    if not passed:
        print("     Warning: Low disk space")

    return passed


def print_summary(checks):
    """Print summary of checks."""
    print("\n" + "=" * 60)
    print("  Pre-Migration Check Summary")
    print("=" * 60)

    passed = sum(1 for c in checks.values() if c is True)
    failed = sum(1 for c in checks.values() if c is False)
    total = len([c for c in checks.values() if c is not False and c != "already_postgres"])

    print(f"\nPassed: {passed}/{total}")
    if failed > 0:
        print(f"Failed: {failed}")

    if all(c is True or c == "already_postgres" for c in checks.values()):
        print("\nStatus: READY TO MIGRATE")
        print("\nNext steps:")
        print("  1. Create Neon PostgreSQL database")
        print("  2. Run: python scripts/migrate_to_postgres.py")
        print("  3. Follow the interactive prompts")
    elif checks.get('database') == "already_postgres":
        print("\nStatus: ALREADY USING POSTGRESQL")
        print("No migration needed.")
    else:
        print("\nStatus: NOT READY")
        print("\nPlease fix the failed checks above before migrating.")
        print("Install missing dependencies: pip install -r requirements.txt")


def main():
    """Run all pre-migration checks."""
    print("=" * 60)
    print("  PostgreSQL Migration - Pre-Flight Check")
    print("=" * 60)

    checks = {
        'python': check_python_version(),
        'dependencies': check_dependencies(),
        'env_file': check_env_file(),
        'database': check_current_database(),
        'sqlite_file': check_sqlite_file(),
        'alembic': check_alembic_config(),
        'scripts': check_scripts(),
        'disk_space': check_disk_space()
    }

    print_summary(checks)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\nError during checks: {e}")
        sys.exit(1)
