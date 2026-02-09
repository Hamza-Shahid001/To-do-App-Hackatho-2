"""
Interactive PostgreSQL Migration Assistant
Guides you through migrating from SQLite to Neon PostgreSQL.
"""
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv, set_key
from sqlmodel import create_engine
import re


class MigrationAssistant:
    def __init__(self):
        self.env_file = Path(__file__).parent.parent / ".env"
        load_dotenv(self.env_file)
        self.current_db_url = os.getenv("DATABASE_URL")

    def print_header(self, text):
        """Print a formatted header."""
        print("\n" + "=" * 60)
        print(f"  {text}")
        print("=" * 60 + "\n")

    def print_step(self, step_num, text):
        """Print a step number."""
        print(f"\n[Step {step_num}] {text}")
        print("-" * 60)

    def check_current_database(self):
        """Check current database configuration."""
        self.print_header("Current Database Configuration")

        if "sqlite" in self.current_db_url.lower():
            print("Current database: SQLite (Development)")
            print(f"Location: {self.current_db_url}")
            print("\nStatus: Ready to migrate to PostgreSQL")
            return "sqlite"
        elif "postgresql" in self.current_db_url.lower():
            print("Current database: PostgreSQL")
            print(f"Connection: {self.current_db_url[:50]}...")
            print("\nStatus: Already using PostgreSQL")
            return "postgresql"
        else:
            print(f"Current database: Unknown ({self.current_db_url})")
            return "unknown"

    def get_neon_instructions(self):
        """Display instructions for getting Neon credentials."""
        self.print_step(1, "Create Neon PostgreSQL Database")

        print("""
1. Open your browser and go to: https://console.neon.tech

2. Sign up or log in:
   - Use GitHub, Google, or email
   - Free tier includes 3GB storage

3. Create a new project:
   - Click "New Project"
   - Name: "todo-api" (or your preferred name)
   - Region: Choose closest to your users
   - Click "Create Project"

4. Get your connection string:
   - Go to project dashboard
   - Click "Connection Details"
   - Copy the connection string
   - Format: postgresql://username:password@ep-xxx-xxx.region.aws.neon.tech/dbname?sslmode=require

5. Keep this connection string ready for the next step.
        """)

        input("\nPress Enter when you have your Neon connection string ready...")

    def validate_postgres_url(self, url):
        """Validate PostgreSQL connection string format."""
        pattern = r'^postgresql://[^:]+:[^@]+@[^/]+/[^?]+(\?.*)?$'
        return bool(re.match(pattern, url))

    def get_connection_string(self):
        """Get PostgreSQL connection string from user."""
        self.print_step(2, "Enter PostgreSQL Connection String")

        print("Paste your Neon PostgreSQL connection string below.")
        print("Format: postgresql://username:password@host/database?sslmode=require")
        print("\nTip: Right-click to paste in most terminals")
        print("(or press Ctrl+C to cancel)\n")

        while True:
            try:
                url = input("PostgreSQL URL: ").strip()

                if not url:
                    print("Error: Connection string cannot be empty")
                    continue

                if not self.validate_postgres_url(url):
                    print("Error: Invalid PostgreSQL connection string format")
                    print("Expected: postgresql://username:password@host/database")
                    retry = input("Try again? (y/n): ").lower()
                    if retry != 'y':
                        return None
                    continue

                return url

            except KeyboardInterrupt:
                print("\n\nCancelled by user.")
                return None

    def test_connection(self, url):
        """Test PostgreSQL connection."""
        self.print_step(3, "Testing Database Connection")

        print("Attempting to connect to PostgreSQL...")

        try:
            engine = create_engine(url, echo=False)
            with engine.connect() as conn:
                print("SUCCESS: Database connection successful!")
                print(f"Connected to: {url.split('@')[1].split('/')[0]}")
                return True
        except Exception as e:
            print(f"ERROR: Connection failed")
            print(f"Reason: {str(e)}")
            print("\nCommon issues:")
            print("  - Check username and password are correct")
            print("  - Ensure sslmode=require is in the URL")
            print("  - Verify the database is active in Neon Console")
            return False

    def backup_sqlite_data(self):
        """Backup SQLite data before migration."""
        self.print_step(4, "Backup SQLite Data (Optional)")

        if "sqlite" not in self.current_db_url.lower():
            print("Skipping: Not using SQLite")
            return True

        print("Do you want to backup your SQLite data?")
        print("This will export all users and todos to a JSON file.")
        backup = input("Backup data? (y/n): ").lower()

        if backup == 'y':
            try:
                from scripts.db_utils import export_sqlite_data
                export_sqlite_data("sqlite_backup.json")
                print("\nBackup saved to: sqlite_backup.json")
                return True
            except Exception as e:
                print(f"Backup failed: {e}")
                print("You can continue without backup or fix the issue.")
                cont = input("Continue anyway? (y/n): ").lower()
                return cont == 'y'

        return True

    def update_env_file(self, new_url):
        """Update .env file with new database URL."""
        self.print_step(5, "Update Configuration")

        print("Updating .env file with PostgreSQL connection...")

        try:
            # Backup current .env
            backup_file = self.env_file.with_suffix('.env.backup')
            if self.env_file.exists():
                import shutil
                shutil.copy(self.env_file, backup_file)
                print(f"Backup created: {backup_file}")

            # Update DATABASE_URL
            set_key(self.env_file, "DATABASE_URL", new_url)

            # Update ENVIRONMENT to production if not already
            current_env = os.getenv("ENVIRONMENT", "development")
            if current_env == "development":
                print("\nNote: ENVIRONMENT is still set to 'development'")
                print("Consider changing to 'production' for production deployments")

            print("SUCCESS: Configuration updated!")
            return True

        except Exception as e:
            print(f"ERROR: Failed to update .env file: {e}")
            return False

    def run_migrations(self):
        """Run database migrations."""
        self.print_step(6, "Run Database Migrations")

        print("Running Alembic migrations to create tables...")

        try:
            import subprocess
            result = subprocess.run(
                ["alembic", "upgrade", "head"],
                capture_output=True,
                text=True,
                cwd=Path(__file__).parent.parent
            )

            if result.returncode == 0:
                print("SUCCESS: Migrations completed!")
                print("\nTables created:")
                print("  - users")
                print("  - todos")
                return True
            else:
                print("ERROR: Migration failed")
                print(result.stderr)
                return False

        except Exception as e:
            print(f"ERROR: {e}")
            print("\nManual migration:")
            print("  Run: alembic upgrade head")
            return False

    def import_data(self):
        """Import data from backup if available."""
        self.print_step(7, "Import Data (Optional)")

        backup_file = Path("sqlite_backup.json")
        if not backup_file.exists():
            print("No backup file found. Skipping data import.")
            return True

        print(f"Found backup file: {backup_file}")
        print("Do you want to import the backed up data?")
        import_data = input("Import data? (y/n): ").lower()

        if import_data == 'y':
            try:
                from scripts.db_utils import import_to_postgres
                import_to_postgres(str(backup_file))
                print("\nSUCCESS: Data imported!")
                return True
            except Exception as e:
                print(f"ERROR: Import failed: {e}")
                return False

        return True

    def verify_migration(self):
        """Verify migration was successful."""
        self.print_step(8, "Verify Migration")

        print("Verifying database setup...")

        try:
            from scripts.db_utils import verify_migration
            verify_migration()
            return True
        except Exception as e:
            print(f"Verification failed: {e}")
            return False

    def create_test_data(self):
        """Offer to create test data."""
        self.print_step(9, "Create Test Data (Optional)")

        print("Would you like to create test data?")
        print("This will create 2 test users and 5 test todos.")
        create = input("Create test data? (y/n): ").lower()

        if create == 'y':
            try:
                from scripts.db_utils import create_test_data
                create_test_data()
                return True
            except Exception as e:
                print(f"Failed to create test data: {e}")
                return False

        return True

    def print_summary(self):
        """Print migration summary."""
        self.print_header("Migration Complete!")

        print("""
Your Todo API is now using PostgreSQL!

Next steps:
  1. Test the application: python main.py
  2. Verify endpoints work: http://localhost:8000/docs
  3. Check Neon Console for database activity
  4. Update production environment variables if deploying

Important reminders:
  - Keep your connection string secure (never commit to git)
  - Monitor your Neon usage in the console
  - Set up backups for production data
  - Consider adding database indexes for performance

Documentation:
  - POSTGRESQL_MIGRATION_GUIDE.md - Complete guide
  - API_ROUTER_INTEGRATION.md - API usage
  - BACKEND_GAP_RESOLUTION.md - All improvements

Need help? Check the documentation or run:
  python scripts/db_utils.py test
        """)

    def run(self):
        """Run the migration assistant."""
        print("\n" + "=" * 60)
        print("  PostgreSQL Migration Assistant")
        print("  Migrate from SQLite to Neon PostgreSQL")
        print("=" * 60)

        # Check current database
        db_type = self.check_current_database()

        if db_type == "postgresql":
            print("\nYou're already using PostgreSQL!")
            print("No migration needed.")
            return

        print("\nThis assistant will guide you through:")
        print("  1. Creating a Neon PostgreSQL database")
        print("  2. Testing the connection")
        print("  3. Backing up existing data (optional)")
        print("  4. Running migrations")
        print("  5. Importing data (optional)")
        print("  6. Verifying the setup")

        proceed = input("\nReady to start? (y/n): ").lower()
        if proceed != 'y':
            print("Migration cancelled.")
            return

        # Step 1: Get Neon instructions
        self.get_neon_instructions()

        # Step 2: Get connection string
        postgres_url = self.get_connection_string()
        if not postgres_url:
            print("\nMigration cancelled.")
            return

        # Step 3: Test connection
        if not self.test_connection(postgres_url):
            print("\nCannot proceed without a working connection.")
            print("Please check your connection string and try again.")
            return

        # Step 4: Backup SQLite data
        if not self.backup_sqlite_data():
            print("\nMigration cancelled.")
            return

        # Step 5: Update .env file
        if not self.update_env_file(postgres_url):
            print("\nFailed to update configuration.")
            return

        # Step 6: Run migrations
        if not self.run_migrations():
            print("\nMigration incomplete. Please run migrations manually.")
            print("Command: alembic upgrade head")
            return

        # Step 7: Import data
        self.import_data()

        # Step 8: Verify migration
        self.verify_migration()

        # Step 9: Create test data
        self.create_test_data()

        # Print summary
        self.print_summary()


if __name__ == "__main__":
    try:
        assistant = MigrationAssistant()
        assistant.run()
    except KeyboardInterrupt:
        print("\n\nMigration cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        print("Please check the documentation or run manually.")
        sys.exit(1)
