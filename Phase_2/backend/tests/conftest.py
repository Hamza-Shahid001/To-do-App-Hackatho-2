"""
Test configuration and fixtures for the Todo API backend.
"""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool
from typing import Generator
import os

from app.database import get_db
from app.models import User, Todo
from app.auth import get_password_hash
from main import app


# Test database setup
@pytest.fixture(name="engine")
def engine_fixture():
    """Create a test database engine."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture(name="session")
def session_fixture(engine) -> Generator[Session, None, None]:
    """Create a test database session."""
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session: Session) -> Generator[TestClient, None, None]:
    """Create a test client with database session override."""
    def get_session_override():
        return session

    app.dependency_overrides[get_db] = get_session_override

    client = TestClient(app)
    yield client

    app.dependency_overrides.clear()


@pytest.fixture(name="test_user")
def test_user_fixture(session: Session) -> User:
    """Create a test user in the database."""
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password=get_password_hash("TestPass123!"),
        is_active=True
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture(name="test_user_2")
def test_user_2_fixture(session: Session) -> User:
    """Create a second test user in the database."""
    user = User(
        username="testuser2",
        email="test2@example.com",
        hashed_password=get_password_hash("TestPass123!"),
        is_active=True
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture(name="inactive_user")
def inactive_user_fixture(session: Session) -> User:
    """Create an inactive test user."""
    user = User(
        username="inactiveuser",
        email="inactive@example.com",
        hashed_password=get_password_hash("TestPass123!"),
        is_active=False
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture(name="auth_token")
def auth_token_fixture(client: TestClient, test_user: User) -> str:
    """Get authentication token for test user."""
    response = client.post(
        "/api/v1/token",
        data={
            "username": test_user.email,
            "password": "TestPass123!"
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture(name="auth_token_2")
def auth_token_2_fixture(client: TestClient, test_user_2: User) -> str:
    """Get authentication token for second test user."""
    response = client.post(
        "/api/v1/token",
        data={
            "username": test_user_2.email,
            "password": "TestPass123!"
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture(name="auth_headers")
def auth_headers_fixture(auth_token: str) -> dict:
    """Get authorization headers with token."""
    return {"Authorization": f"Bearer {auth_token}"}


@pytest.fixture(name="auth_headers_2")
def auth_headers_2_fixture(auth_token_2: str) -> dict:
    """Get authorization headers for second user."""
    return {"Authorization": f"Bearer {auth_token_2}"}


@pytest.fixture(name="test_todo")
def test_todo_fixture(session: Session, test_user: User) -> Todo:
    """Create a test todo in the database."""
    todo = Todo(
        title="Test Todo",
        description="This is a test todo",
        completed=False,
        owner_id=test_user.id
    )
    session.add(todo)
    session.commit()
    session.refresh(todo)
    return todo


@pytest.fixture(name="test_todos")
def test_todos_fixture(session: Session, test_user: User) -> list[Todo]:
    """Create multiple test todos."""
    todos = [
        Todo(
            title=f"Test Todo {i}",
            description=f"Description {i}",
            completed=i % 2 == 0,
            owner_id=test_user.id
        )
        for i in range(1, 6)
    ]
    for todo in todos:
        session.add(todo)
    session.commit()
    for todo in todos:
        session.refresh(todo)
    return todos


@pytest.fixture(autouse=True)
def reset_rate_limiter():
    """Reset rate limiter between tests."""
    from app.core.security import rate_limiter
    rate_limiter.attempts.clear()
    yield
    rate_limiter.attempts.clear()
