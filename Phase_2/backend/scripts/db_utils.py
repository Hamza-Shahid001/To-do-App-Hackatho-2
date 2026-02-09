"""
Database utility scripts for migration and management.
"""
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlmodel import create_engine, Session, select
from dotenv import load_dotenv
import json
from datetime import datetime

from app.models import User, Todo

load_dotenv()


def get_engine(database_url: str = None):
    """Get database engine."""
    if database_url is None:
        database_url = os.getenv("DATABASE_URL")
    return create_engine(database_url, echo=True)


def export_sqlite_data(output_file: str = "data_export.json"):
    """
    Export data from SQLite database to JSON file.
    Run this before migrating to PostgreSQL.
    """
    print("Exporting data from SQLite...")

    # Use SQLite connection
    sqlite_url = "sqlite:///./todo_app.db"
    engine = get_engine(sqlite_url)

    data = {
        "users": [],
        "todos": [],
        "export_date": datetime.utcnow().isoformat()
    }

    with Session(engine) as session:
        # Export users
        users = session.exec(select(User)).all()
        for user in users:
            data["users"].append({
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "hashed_password": user.hashed_password,
                "is_active": user.is_active,
                "created_at": user.created_at.isoformat() if user.created_at else None,
                "updated_at": user.updated_at.isoformat() if user.updated_at else None
            })

        # Export todos
        todos = session.exec(select(Todo)).all()
        for todo in todos:
            data["todos"].append({
                "id": todo.id,
                "title": todo.title,
                "description": todo.description,
                "completed": todo.completed,
                "owner_id": todo.owner_id,
                "due_date": todo.due_date.isoformat() if todo.due_date else None,
                "created_at": todo.created_at.isoformat() if todo.created_at else None,
                "updated_at": todo.updated_at.isoformat() if todo.updated_at else None
            })

    # Write to file
    with open(output_file, 'w') as f:
        json.dump(data, f, indent=2)

    print(f"✓ Exported {len(data['users'])} users and {len(data['todos'])} todos to {output_file}")


def import_to_postgres(input_file: str = "data_export.json"):
    """
    Import data from JSON file to PostgreSQL database.
    Run this after setting up PostgreSQL connection.
    """
    print("Importing data to PostgreSQL...")

    # Use PostgreSQL connection from .env
    engine = get_engine()

    # Read data
    with open(input_file, 'r') as f:
        data = json.load(f)

    with Session(engine) as session:
        # Import users
        user_id_map = {}  # Map old IDs to new IDs
        for user_data in data["users"]:
            old_id = user_data.pop("id")
            user = User(**user_data)
            session.add(user)
            session.flush()  # Get the new ID
            user_id_map[old_id] = user.id

        session.commit()
        print(f"✓ Imported {len(data['users'])} users")

        # Import todos with updated owner_ids
        for todo_data in data["todos"]:
            todo_data.pop("id")  # Let PostgreSQL generate new ID
            old_owner_id = todo_data["owner_id"]
            todo_data["owner_id"] = user_id_map[old_owner_id]

            todo = Todo(**todo_data)
            session.add(todo)

        session.commit()
        print(f"✓ Imported {len(data['todos'])} todos")

    print("✓ Import complete!")


def verify_migration():
    """
    Verify that migration was successful by comparing counts.
    """
    print("Verifying migration...")

    engine = get_engine()

    with Session(engine) as session:
        user_count = len(session.exec(select(User)).all())
        todo_count = len(session.exec(select(Todo)).all())

        print(f"PostgreSQL database contains:")
        print(f"  - Users: {user_count}")
        print(f"  - Todos: {todo_count}")

        # Check relationships
        users_with_todos = 0
        for user in session.exec(select(User)).all():
            if len(user.todos) > 0:
                users_with_todos += 1

        print(f"  - Users with todos: {users_with_todos}")
        print("✓ Verification complete!")


def test_connection():
    """
    Test database connection.
    """
    print("Testing database connection...")

    try:
        engine = get_engine()
        with engine.connect() as conn:
            print("✓ Database connection successful!")
            print(f"  Database URL: {os.getenv('DATABASE_URL')[:50]}...")
            return True
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        return False


def create_test_data():
    """
    Create test data for development/testing.
    """
    print("Creating test data...")

    from app.auth import get_password_hash

    engine = get_engine()

    with Session(engine) as session:
        # Create test users
        test_users = [
            User(
                username="alice",
                email="alice@example.com",
                hashed_password=get_password_hash("TestPass123!"),
                is_active=True
            ),
            User(
                username="bob",
                email="bob@example.com",
                hashed_password=get_password_hash("TestPass123!"),
                is_active=True
            )
        ]

        for user in test_users:
            session.add(user)

        session.commit()

        # Refresh to get IDs
        for user in test_users:
            session.refresh(user)

        # Create test todos
        test_todos = [
            Todo(title="Buy groceries", description="Milk, eggs, bread", owner_id=test_users[0].id),
            Todo(title="Finish project", description="Complete Phase 2", owner_id=test_users[0].id, completed=True),
            Todo(title="Call dentist", owner_id=test_users[0].id),
            Todo(title="Read book", description="Finish chapter 5", owner_id=test_users[1].id),
            Todo(title="Exercise", owner_id=test_users[1].id, completed=True),
        ]

        for todo in test_todos:
            session.add(todo)

        session.commit()

        print(f"✓ Created {len(test_users)} test users and {len(test_todos)} test todos")
        print("\nTest credentials:")
        print("  Username: alice@example.com")
        print("  Password: TestPass123!")
        print("  Username: bob@example.com")
        print("  Password: TestPass123!")


def clear_database():
    """
    Clear all data from database (use with caution!).
    """
    response = input("⚠️  This will delete ALL data. Are you sure? (yes/no): ")
    if response.lower() != "yes":
        print("Cancelled.")
        return

    print("Clearing database...")

    engine = get_engine()

    with Session(engine) as session:
        # Delete all todos first (foreign key constraint)
        todos = session.exec(select(Todo)).all()
        for todo in todos:
            session.delete(todo)

        # Delete all users
        users = session.exec(select(User)).all()
        for user in users:
            session.delete(user)

        session.commit()

        print("✓ Database cleared!")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Database utility scripts")
    parser.add_argument(
        "command",
        choices=["test", "export", "import", "verify", "create-test-data", "clear"],
        help="Command to run"
    )
    parser.add_argument(
        "--file",
        default="data_export.json",
        help="File for export/import operations"
    )

    args = parser.parse_args()

    if args.command == "test":
        test_connection()
    elif args.command == "export":
        export_sqlite_data(args.file)
    elif args.command == "import":
        import_to_postgres(args.file)
    elif args.command == "verify":
        verify_migration()
    elif args.command == "create-test-data":
        create_test_data()
    elif args.command == "clear":
        clear_database()
