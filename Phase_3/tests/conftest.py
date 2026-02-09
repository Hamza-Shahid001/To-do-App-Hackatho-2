"""
Pytest Configuration and Fixtures

Shared test fixtures and configuration for Phase 3 tests.
"""

import pytest
from sqlmodel import create_engine, Session, SQLModel
from fastapi.testclient import TestClient


@pytest.fixture(name="test_engine")
def test_engine_fixture():
    """Create test database engine"""
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)
    yield engine
    SQLModel.metadata.drop_all(engine)


@pytest.fixture(name="test_session")
def test_session_fixture(test_engine):
    """Create test database session"""
    with Session(test_engine) as session:
        yield session


@pytest.fixture(name="test_client")
def test_client_fixture():
    """Create test API client"""
    from src.main import app
    return TestClient(app)


@pytest.fixture
def sample_user_id():
    """Sample user ID for testing"""
    return "test-user-123"


@pytest.fixture
def sample_task_data():
    """Sample task data for testing"""
    return {
        "title": "Test Task",
        "description": "This is a test task",
        "completed": False,
    }
