"""
Unit tests for todos endpoints.
Tests: create, read, update, delete todos with authorization checks.
"""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session
from datetime import datetime, timedelta

from app.models import User, Todo


@pytest.mark.todos
class TestCreateTodo:
    """Test todo creation endpoint."""

    def test_create_todo_success(self, client: TestClient, auth_headers: dict):
        """Test successful todo creation."""
        response = client.post(
            "/api/v1/todos/",
            headers=auth_headers,
            json={
                "title": "New Todo",
                "description": "This is a new todo",
                "completed": False
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "New Todo"
        assert data["description"] == "This is a new todo"
        assert data["completed"] is False
        assert "id" in data
        assert "owner_id" in data
        assert "created_at" in data

    def test_create_todo_with_due_date(self, client: TestClient, auth_headers: dict):
        """Test todo creation with due date."""
        due_date = (datetime.utcnow() + timedelta(days=7)).isoformat()
        response = client.post(
            "/api/v1/todos/",
            headers=auth_headers,
            json={
                "title": "Todo with due date",
                "description": "Has a due date",
                "completed": False,
                "due_date": due_date
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["due_date"] is not None

    def test_create_todo_minimal(self, client: TestClient, auth_headers: dict):
        """Test todo creation with minimal fields."""
        response = client.post(
            "/api/v1/todos/",
            headers=auth_headers,
            json={
                "title": "Minimal Todo"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Minimal Todo"
        assert data["description"] is None
        assert data["completed"] is False

    def test_create_todo_unauthenticated(self, client: TestClient):
        """Test todo creation without authentication."""
        response = client.post(
            "/api/v1/todos/",
            json={
                "title": "Unauthorized Todo"
            }
        )
        assert response.status_code == 401

    def test_create_todo_empty_title(self, client: TestClient, auth_headers: dict):
        """Test todo creation with empty title."""
        response = client.post(
            "/api/v1/todos/",
            headers=auth_headers,
            json={
                "title": ""
            }
        )
        assert response.status_code == 422  # Validation error


@pytest.mark.todos
class TestReadTodos:
    """Test reading todos endpoints."""

    def test_read_todos_empty(self, client: TestClient, auth_headers: dict):
        """Test reading todos when user has none."""
        response = client.get("/api/v1/todos/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0

    def test_read_todos_list(self, client: TestClient, auth_headers: dict, test_todos: list[Todo]):
        """Test reading list of todos."""
        response = client.get("/api/v1/todos/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 5
        assert all("id" in todo for todo in data)
        assert all("title" in todo for todo in data)

    def test_read_todos_pagination(self, client: TestClient, auth_headers: dict, test_todos: list[Todo]):
        """Test todos pagination."""
        response = client.get("/api/v1/todos/?skip=2&limit=2", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_read_todos_unauthenticated(self, client: TestClient):
        """Test reading todos without authentication."""
        response = client.get("/api/v1/todos/")
        assert response.status_code == 401

    def test_read_todos_isolation(
        self,
        client: TestClient,
        auth_headers: dict,
        auth_headers_2: dict,
        test_user: User,
        test_user_2: User,
        session: Session
    ):
        """Test that users can only see their own todos."""
        # Create todo for user 1
        todo1 = Todo(title="User 1 Todo", owner_id=test_user.id)
        session.add(todo1)

        # Create todo for user 2
        todo2 = Todo(title="User 2 Todo", owner_id=test_user_2.id)
        session.add(todo2)
        session.commit()

        # User 1 should only see their todo
        response1 = client.get("/api/v1/todos/", headers=auth_headers)
        assert response1.status_code == 200
        data1 = response1.json()
        assert len(data1) == 1
        assert data1[0]["title"] == "User 1 Todo"

        # User 2 should only see their todo
        response2 = client.get("/api/v1/todos/", headers=auth_headers_2)
        assert response2.status_code == 200
        data2 = response2.json()
        assert len(data2) == 1
        assert data2[0]["title"] == "User 2 Todo"


@pytest.mark.todos
class TestReadSingleTodo:
    """Test reading a single todo."""

    def test_read_todo_success(self, client: TestClient, auth_headers: dict, test_todo: Todo):
        """Test reading a specific todo."""
        response = client.get(f"/api/v1/todos/{test_todo.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_todo.id
        assert data["title"] == test_todo.title
        assert data["description"] == test_todo.description

    def test_read_todo_not_found(self, client: TestClient, auth_headers: dict):
        """Test reading non-existent todo."""
        response = client.get("/api/v1/todos/99999", headers=auth_headers)
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_read_todo_unauthorized_access(
        self,
        client: TestClient,
        auth_headers_2: dict,
        test_todo: Todo
    ):
        """Test that user cannot read another user's todo."""
        response = client.get(f"/api/v1/todos/{test_todo.id}", headers=auth_headers_2)
        assert response.status_code == 404  # Should not reveal existence

    def test_read_todo_unauthenticated(self, client: TestClient, test_todo: Todo):
        """Test reading todo without authentication."""
        response = client.get(f"/api/v1/todos/{test_todo.id}")
        assert response.status_code == 401


@pytest.mark.todos
class TestUpdateTodo:
    """Test updating todos."""

    def test_update_todo_title(self, client: TestClient, auth_headers: dict, test_todo: Todo):
        """Test updating todo title."""
        response = client.put(
            f"/api/v1/todos/{test_todo.id}",
            headers=auth_headers,
            json={"title": "Updated Title"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Title"
        assert data["description"] == test_todo.description  # Unchanged

    def test_update_todo_description(self, client: TestClient, auth_headers: dict, test_todo: Todo):
        """Test updating todo description."""
        response = client.put(
            f"/api/v1/todos/{test_todo.id}",
            headers=auth_headers,
            json={"description": "Updated description"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["description"] == "Updated description"

    def test_update_todo_completed(self, client: TestClient, auth_headers: dict, test_todo: Todo):
        """Test toggling todo completion status."""
        response = client.put(
            f"/api/v1/todos/{test_todo.id}",
            headers=auth_headers,
            json={"completed": True}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["completed"] is True

    def test_update_todo_multiple_fields(self, client: TestClient, auth_headers: dict, test_todo: Todo):
        """Test updating multiple fields at once."""
        response = client.put(
            f"/api/v1/todos/{test_todo.id}",
            headers=auth_headers,
            json={
                "title": "New Title",
                "description": "New Description",
                "completed": True
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "New Title"
        assert data["description"] == "New Description"
        assert data["completed"] is True

    def test_update_todo_not_found(self, client: TestClient, auth_headers: dict):
        """Test updating non-existent todo."""
        response = client.put(
            "/api/v1/todos/99999",
            headers=auth_headers,
            json={"title": "Updated"}
        )
        assert response.status_code == 404

    def test_update_todo_unauthorized(
        self,
        client: TestClient,
        auth_headers_2: dict,
        test_todo: Todo
    ):
        """Test that user cannot update another user's todo."""
        response = client.put(
            f"/api/v1/todos/{test_todo.id}",
            headers=auth_headers_2,
            json={"title": "Hacked"}
        )
        assert response.status_code == 404

    def test_update_todo_unauthenticated(self, client: TestClient, test_todo: Todo):
        """Test updating todo without authentication."""
        response = client.put(
            f"/api/v1/todos/{test_todo.id}",
            json={"title": "Updated"}
        )
        assert response.status_code == 401


@pytest.mark.todos
class TestDeleteTodo:
    """Test deleting todos."""

    def test_delete_todo_success(self, client: TestClient, auth_headers: dict, test_todo: Todo):
        """Test successful todo deletion."""
        response = client.delete(f"/api/v1/todos/{test_todo.id}", headers=auth_headers)
        assert response.status_code == 200
        assert "deleted" in response.json()["message"].lower()

        # Verify todo is deleted
        get_response = client.get(f"/api/v1/todos/{test_todo.id}", headers=auth_headers)
        assert get_response.status_code == 404

    def test_delete_todo_not_found(self, client: TestClient, auth_headers: dict):
        """Test deleting non-existent todo."""
        response = client.delete("/api/v1/todos/99999", headers=auth_headers)
        assert response.status_code == 404

    def test_delete_todo_unauthorized(
        self,
        client: TestClient,
        auth_headers_2: dict,
        test_todo: Todo
    ):
        """Test that user cannot delete another user's todo."""
        response = client.delete(f"/api/v1/todos/{test_todo.id}", headers=auth_headers_2)
        assert response.status_code == 404

    def test_delete_todo_unauthenticated(self, client: TestClient, test_todo: Todo):
        """Test deleting todo without authentication."""
        response = client.delete(f"/api/v1/todos/{test_todo.id}")
        assert response.status_code == 401


@pytest.mark.todos
@pytest.mark.integration
class TestTodoWorkflow:
    """Integration tests for complete todo workflows."""

    def test_complete_todo_lifecycle(self, client: TestClient, auth_headers: dict):
        """Test complete CRUD lifecycle of a todo."""
        # Create
        create_response = client.post(
            "/api/v1/todos/",
            headers=auth_headers,
            json={
                "title": "Lifecycle Todo",
                "description": "Testing full lifecycle"
            }
        )
        assert create_response.status_code == 200
        todo_id = create_response.json()["id"]

        # Read
        read_response = client.get(f"/api/v1/todos/{todo_id}", headers=auth_headers)
        assert read_response.status_code == 200
        assert read_response.json()["title"] == "Lifecycle Todo"

        # Update
        update_response = client.put(
            f"/api/v1/todos/{todo_id}",
            headers=auth_headers,
            json={"completed": True}
        )
        assert update_response.status_code == 200
        assert update_response.json()["completed"] is True

        # Delete
        delete_response = client.delete(f"/api/v1/todos/{todo_id}", headers=auth_headers)
        assert delete_response.status_code == 200

        # Verify deletion
        verify_response = client.get(f"/api/v1/todos/{todo_id}", headers=auth_headers)
        assert verify_response.status_code == 404

    def test_multiple_users_isolation(
        self,
        client: TestClient,
        auth_headers: dict,
        auth_headers_2: dict
    ):
        """Test that multiple users' todos are properly isolated."""
        # User 1 creates todos
        for i in range(3):
            client.post(
                "/api/v1/todos/",
                headers=auth_headers,
                json={"title": f"User 1 Todo {i}"}
            )

        # User 2 creates todos
        for i in range(2):
            client.post(
                "/api/v1/todos/",
                headers=auth_headers_2,
                json={"title": f"User 2 Todo {i}"}
            )

        # Verify user 1 sees only their todos
        user1_response = client.get("/api/v1/todos/", headers=auth_headers)
        assert len(user1_response.json()) == 3

        # Verify user 2 sees only their todos
        user2_response = client.get("/api/v1/todos/", headers=auth_headers_2)
        assert len(user2_response.json()) == 2
