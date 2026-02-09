"""
Unit tests for users endpoints.
Tests: user profile retrieval and user-related operations.
"""
import pytest
from fastapi.testclient import TestClient

from app.models import User


@pytest.mark.users
class TestGetCurrentUser:
    """Test getting current user information."""

    def test_get_current_user_success(self, client: TestClient, auth_headers: dict, test_user: User):
        """Test successfully retrieving current user information."""
        response = client.get("/api/v1/users/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == test_user.username
        assert data["email"] == test_user.email
        assert data["is_active"] is True
        assert "hashed_password" not in data
        assert "id" in data
        assert "created_at" in data

    def test_get_current_user_unauthenticated(self, client: TestClient):
        """Test getting current user without authentication."""
        response = client.get("/api/v1/users/me")
        assert response.status_code == 401

    def test_get_current_user_invalid_token(self, client: TestClient):
        """Test getting current user with invalid token."""
        response = client.get(
            "/api/v1/users/me",
            headers={"Authorization": "Bearer invalid_token"}
        )
        assert response.status_code == 401

    def test_get_current_user_expired_token(self, client: TestClient):
        """Test getting current user with expired token."""
        # This would require creating an expired token
        # For now, we test with a malformed token
        expired_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0IiwiZXhwIjoxfQ.invalid"
        response = client.get(
            "/api/v1/users/me",
            headers={"Authorization": f"Bearer {expired_token}"}
        )
        assert response.status_code == 401

    def test_get_current_user_includes_todos(
        self,
        client: TestClient,
        auth_headers: dict,
        test_user: User,
        test_todos: list
    ):
        """Test that current user response includes todos relationship."""
        response = client.get("/api/v1/users/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "todos" in data
        assert isinstance(data["todos"], list)
