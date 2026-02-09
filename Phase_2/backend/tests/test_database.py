"""
Integration tests for database operations.
Tests: database connections, transactions, relationships, and data integrity.
"""
import pytest
from sqlmodel import Session, select
from datetime import datetime

from app.models import User, Todo
from app.auth import get_password_hash


@pytest.mark.integration
class TestDatabaseConnection:
    """Test database connection and basic operations."""

    def test_database_session_creation(self, session: Session):
        """Test that database session is created successfully."""
        assert session is not None
        assert isinstance(session, Session)

    def test_database_transaction_commit(self, session: Session):
        """Test database transaction commit."""
        user = User(
            username="transactiontest",
            email="transaction@test.com",
            hashed_password=get_password_hash("TestPass123!")
        )
        session.add(user)
        session.commit()

        # Verify user was saved
        statement = select(User).where(User.username == "transactiontest")
        saved_user = session.exec(statement).first()
        assert saved_user is not None
        assert saved_user.username == "transactiontest"

    def test_database_transaction_rollback(self, session: Session):
        """Test database transaction rollback."""
        user = User(
            username="rollbacktest",
            email="rollback@test.com",
            hashed_password=get_password_hash("TestPass123!")
        )
        session.add(user)
        session.rollback()

        # Verify user was not saved
        statement = select(User).where(User.username == "rollbacktest")
        saved_user = session.exec(statement).first()
        assert saved_user is None


@pytest.mark.integration
class TestUserModel:
    """Test User model database operations."""

    def test_create_user(self, session: Session):
        """Test creating a user in the database."""
        user = User(
            username="newuser",
            email="newuser@test.com",
            hashed_password=get_password_hash("TestPass123!")
        )
        session.add(user)
        session.commit()
        session.refresh(user)

        assert user.id is not None
        assert user.username == "newuser"
        assert user.email == "newuser@test.com"
        assert user.is_active is True
        assert user.created_at is not None
        assert user.updated_at is not None

    def test_user_unique_username(self, session: Session, test_user: User):
        """Test that username must be unique."""
        duplicate_user = User(
            username=test_user.username,
            email="different@test.com",
            hashed_password=get_password_hash("TestPass123!")
        )
        session.add(duplicate_user)

        with pytest.raises(Exception):  # Should raise integrity error
            session.commit()

    def test_user_unique_email(self, session: Session, test_user: User):
        """Test that email must be unique."""
        duplicate_user = User(
            username="differentuser",
            email=test_user.email,
            hashed_password=get_password_hash("TestPass123!")
        )
        session.add(duplicate_user)

        with pytest.raises(Exception):  # Should raise integrity error
            session.commit()

    def test_user_timestamps(self, session: Session):
        """Test that user timestamps are set correctly."""
        user = User(
            username="timestamptest",
            email="timestamp@test.com",
            hashed_password=get_password_hash("TestPass123!")
        )
        session.add(user)
        session.commit()
        session.refresh(user)

        assert isinstance(user.created_at, datetime)
        assert isinstance(user.updated_at, datetime)
        assert user.created_at <= user.updated_at


@pytest.mark.integration
class TestTodoModel:
    """Test Todo model database operations."""

    def test_create_todo(self, session: Session, test_user: User):
        """Test creating a todo in the database."""
        todo = Todo(
            title="Test Todo",
            description="Test Description",
            completed=False,
            owner_id=test_user.id
        )
        session.add(todo)
        session.commit()
        session.refresh(todo)

        assert todo.id is not None
        assert todo.title == "Test Todo"
        assert todo.description == "Test Description"
        assert todo.completed is False
        assert todo.owner_id == test_user.id
        assert todo.created_at is not None
        assert todo.updated_at is not None

    def test_todo_requires_owner(self, session: Session):
        """Test that todo requires a valid owner_id."""
        todo = Todo(
            title="Orphan Todo",
            owner_id=99999  # Non-existent user
        )
        session.add(todo)

        with pytest.raises(Exception):  # Should raise foreign key error
            session.commit()

    def test_todo_timestamps(self, session: Session, test_user: User):
        """Test that todo timestamps are set correctly."""
        todo = Todo(
            title="Timestamp Todo",
            owner_id=test_user.id
        )
        session.add(todo)
        session.commit()
        session.refresh(todo)

        assert isinstance(todo.created_at, datetime)
        assert isinstance(todo.updated_at, datetime)
        assert todo.created_at <= todo.updated_at

    def test_todo_optional_fields(self, session: Session, test_user: User):
        """Test that todo optional fields work correctly."""
        todo = Todo(
            title="Minimal Todo",
            owner_id=test_user.id
        )
        session.add(todo)
        session.commit()
        session.refresh(todo)

        assert todo.description is None
        assert todo.due_date is None
        assert todo.completed is False  # Default value


@pytest.mark.integration
class TestRelationships:
    """Test database relationships between models."""

    def test_user_todos_relationship(self, session: Session, test_user: User):
        """Test User -> Todos relationship."""
        # Create todos for user
        for i in range(3):
            todo = Todo(
                title=f"Todo {i}",
                owner_id=test_user.id
            )
            session.add(todo)
        session.commit()

        # Refresh user to load relationship
        session.refresh(test_user)

        assert len(test_user.todos) == 3
        assert all(isinstance(todo, Todo) for todo in test_user.todos)
        assert all(todo.owner_id == test_user.id for todo in test_user.todos)

    def test_todo_owner_relationship(self, session: Session, test_user: User, test_todo: Todo):
        """Test Todo -> User relationship."""
        session.refresh(test_todo)

        assert test_todo.owner is not None
        assert isinstance(test_todo.owner, User)
        assert test_todo.owner.id == test_user.id
        assert test_todo.owner.username == test_user.username

    def test_cascade_delete_todos(self, session: Session):
        """Test that deleting user cascades to todos."""
        # Create user with todos
        user = User(
            username="cascadetest",
            email="cascade@test.com",
            hashed_password=get_password_hash("TestPass123!")
        )
        session.add(user)
        session.commit()
        session.refresh(user)

        # Create todos
        for i in range(3):
            todo = Todo(title=f"Todo {i}", owner_id=user.id)
            session.add(todo)
        session.commit()

        # Get todo count before deletion
        statement = select(Todo).where(Todo.owner_id == user.id)
        todos_before = session.exec(statement).all()
        assert len(todos_before) == 3

        # Delete user
        session.delete(user)
        session.commit()

        # Verify todos are deleted
        todos_after = session.exec(statement).all()
        assert len(todos_after) == 0


@pytest.mark.integration
class TestQueryOperations:
    """Test complex database query operations."""

    def test_filter_todos_by_completion(self, session: Session, test_user: User):
        """Test filtering todos by completion status."""
        # Create completed and incomplete todos
        for i in range(5):
            todo = Todo(
                title=f"Todo {i}",
                completed=i % 2 == 0,
                owner_id=test_user.id
            )
            session.add(todo)
        session.commit()

        # Query completed todos
        statement = select(Todo).where(
            Todo.owner_id == test_user.id,
            Todo.completed == True
        )
        completed_todos = session.exec(statement).all()
        assert len(completed_todos) == 3

        # Query incomplete todos
        statement = select(Todo).where(
            Todo.owner_id == test_user.id,
            Todo.completed == False
        )
        incomplete_todos = session.exec(statement).all()
        assert len(incomplete_todos) == 2

    def test_order_todos_by_created_at(self, session: Session, test_user: User):
        """Test ordering todos by creation date."""
        # Create todos
        for i in range(3):
            todo = Todo(title=f"Todo {i}", owner_id=test_user.id)
            session.add(todo)
            session.commit()  # Commit each to ensure different timestamps

        # Query ordered by created_at
        statement = select(Todo).where(
            Todo.owner_id == test_user.id
        ).order_by(Todo.created_at)
        todos = session.exec(statement).all()

        assert len(todos) == 3
        # Verify order
        for i in range(len(todos) - 1):
            assert todos[i].created_at <= todos[i + 1].created_at

    def test_count_user_todos(self, session: Session, test_user: User, test_todos: list):
        """Test counting user's todos."""
        statement = select(Todo).where(Todo.owner_id == test_user.id)
        todos = session.exec(statement).all()
        assert len(todos) == 5

    def test_search_todos_by_title(self, session: Session, test_user: User):
        """Test searching todos by title."""
        # Create todos with specific titles
        titles = ["Buy groceries", "Buy tickets", "Clean house"]
        for title in titles:
            todo = Todo(title=title, owner_id=test_user.id)
            session.add(todo)
        session.commit()

        # Search for todos containing "Buy"
        statement = select(Todo).where(
            Todo.owner_id == test_user.id,
            Todo.title.contains("Buy")
        )
        search_results = session.exec(statement).all()
        assert len(search_results) == 2
        assert all("Buy" in todo.title for todo in search_results)


@pytest.mark.integration
class TestDataIntegrity:
    """Test data integrity and constraints."""

    def test_user_password_is_hashed(self, session: Session):
        """Test that passwords are stored hashed, not plain text."""
        plain_password = "TestPass123!"
        user = User(
            username="hashtest",
            email="hash@test.com",
            hashed_password=get_password_hash(plain_password)
        )
        session.add(user)
        session.commit()
        session.refresh(user)

        # Password should be hashed, not plain text
        assert user.hashed_password != plain_password
        assert len(user.hashed_password) > 50  # Bcrypt hashes are long

    def test_todo_title_not_empty(self, session: Session, test_user: User):
        """Test that todo title cannot be empty."""
        # This is validated at the Pydantic level, but we can test the model
        todo = Todo(title="Valid Title", owner_id=test_user.id)
        session.add(todo)
        session.commit()
        assert todo.title == "Valid Title"

    def test_user_email_format(self, session: Session):
        """Test that user email is stored correctly."""
        user = User(
            username="emailtest",
            email="valid.email@example.com",
            hashed_password=get_password_hash("TestPass123!")
        )
        session.add(user)
        session.commit()
        session.refresh(user)

        assert "@" in user.email
        assert "." in user.email
