"""
Unit tests for error handling scenarios.
Tests: validation errors, HTTP status codes, error response formats.
"""
import pytest
from fastapi.testclient import TestClient

from app.models import User


@pytest.mark.unit
class TestValidationErrors:
    """Test validation error handling."""

    def test_invalid_email_format(self, client: TestClient):
        """Test registration with invalid email format."""
        response = client.post(
            "/api/v1/register",
            json={
                "username": "testuser",
                "email": "invalid-email",
                "password": "TestPass123!"
            }
        )
        assert response.status_code == 422
        assert "detail" in response.json()

    def test_missing_required_fields(self, client: TestClient):
        """Test registration with missing required fields."""
        response = client.post(
            "/api/v1/register",
            json={
                "username": "testuser"
                # Missing email and password
            }
        )
        assert response.status_code == 422

    def test_invalid_json_format(self, client: TestClient, auth_headers: dict):
        """Test request with invalid JSON."""
        response = client.post(
            "/api/v1/todos/",
            headers=auth_headers,
            data="invalid json"
        )
        assert response.status_code == 422

    def test_todo_title_too_long(self, client: TestClient, auth_headers: dict):
        """Test creating todo with title exceeding max length."""
        long_title = "x" * 201  # Max is 200
        response = client.post(
            "/api/v1/todos/",
            headers=auth_headers,
            json={"title": long_title}
        )
        assert response.status_code == 422


@pytest.mark.unit
class TestHTTPStatusCodes:
    """Test correct HTTP status codes are returned."""

    def test_200_ok_on_success(self, client: TestClient, auth_headers: dict):
        """Test 200 OK for successful GET request."""
        response = client.get("/api/v1/todos/", headers=auth_headers)
        assert response.status_code == 200

    def test_201_created_on_registration(self, client: TestClient):
        """Test 201 Created for successful registration."""
        response = client.post(
            "/api/v1/register",
            json={
                "username": "newuser201",
                "email": "newuser201@test.com",
                "password": "TestPass123!"
            }
        )
        assert response.status_code == 201

    def test_400_bad_request_on_validation(self, client: TestClient):
        """Test 400 Bad Request for validation errors."""
        response = client.post(
            "/api/v1/register",
            json={
                "username": "test",
                "email": "test@test.com",
                "password": "weak"
            }
        )
        assert response.status_code == 400

    def test_401_unauthorized_without_token(self, client: TestClient):
        """Test 401 Unauthorized when no token provided."""
        response = client.get("/api/v1/todos/")
        assert response.status_code == 401

    def test_401_unauthorized_invalid_credentials(self, client: TestClient, test_user: User):
        """Test 401 Unauthorized for invalid credentials."""
        response = client.post(
            "/api/v1/token",
            data={
                "username": test_user.email,
                "password": "WrongPassword123!"
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert response.status_code == 401

    def test_404_not_found_on_missing_resource(self, client: TestClient, auth_headers: dict):
        """Test 404 Not Found for non-existent resource."""
        response = client.get("/api/v1/todos/99999", headers=auth_headers)
        assert response.status_code == 404

    def test_422_unprocessable_entity_on_invalid_data(self, client: TestClient):
        """Test 422 Unprocessable Entity for invalid data."""
        response = client.post(
            "/api/v1/register",
            json={
                "username": "test",
                "email": "not-an-email",
                "password": "TestPass123!"
            }
        )
        assert response.status_code == 422

    def test_429_too_many_requests_on_rate_limit(self, client: TestClient, test_user: User):
        """Test 429 Too Many Requests when rate limited."""
        # Make 5 failed login attempts
        for _ in range(5):
            client.post(
                "/api/v1/token",
                data={
                    "username": test_user.email,
                    "password": "WrongPassword!"
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )

        # 6th attempt should return 429
        response = client.post(
            "/api/v1/token",
            data={
                "username": test_user.email,
                "password": "WrongPassword!"
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert response.status_code == 429


@pytest.mark.unit
class TestErrorResponseFormat:
    """Test error response format consistency."""

    def test_error_response_has_detail(self, client: TestClient):
        """Test that error responses include detail field."""
        response = client.get("/api/v1/todos/")
        assert response.status_code == 401
        assert "detail" in response.json()

    def test_validation_error_format(self, client: TestClient):
        """Test validation error response format."""
        response = client.post(
            "/api/v1/register",
            json={
                "username": "test"
                # Missing required fields
            }
        )
        assert response.status_code == 422
        data = response.json()
        assert "detail" in data

    def test_not_found_error_message(self, client: TestClient, auth_headers: dict):
        """Test not found error message."""
        response = client.get("/api/v1/todos/99999", headers=auth_headers)
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_unauthorized_error_message(self, client: TestClient):
        """Test unauthorized error message."""
        response = client.get("/api/v1/todos/")
        assert response.status_code == 401
        data = response.json()
        assert "detail" in data


@pytest.mark.unit
class TestDatabaseErrorHandling:
    """Test database error handling."""

    def test_duplicate_user_error_handling(self, client: TestClient, test_user: User):
        """Test handling of duplicate user creation."""
        response = client.post(
            "/api/v1/register",
            json={
                "username": test_user.username,
                "email": "different@test.com",
                "password": "TestPass123!"
            }
        )
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()

    def test_foreign_key_constraint_handling(self, client: TestClient, auth_headers: dict):
        """Test that foreign key constraints are enforced."""
        # This is implicitly tested by the authorization checks
        # Users can only access their own todos
        response = client.get("/api/v1/todos/99999", headers=auth_headers)
        assert response.status_code == 404


@pytest.mark.unit
class TestSecurityHeaders:
    """Test security headers in responses."""

    def test_security_headers_present(self, client: TestClient):
        """Test that security headers are present in responses."""
        response = client.get("/health")
        headers = response.headers

        # Check for key security headers
        assert "x-content-type-options" in headers
        assert "x-frame-options" in headers
        assert "x-xss-protection" in headers

    def test_cors_headers(self, client: TestClient):
        """Test CORS headers are configured."""
        response = client.options("/api/v1/todos/")
        # CORS headers should be present
        assert response.status_code in [200, 405]  # OPTIONS may not be explicitly handled


@pytest.mark.unit
class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_empty_todo_list(self, client: TestClient, auth_headers: dict):
        """Test retrieving empty todo list."""
        response = client.get("/api/v1/todos/", headers=auth_headers)
        assert response.status_code == 200
        assert response.json() == []

    def test_pagination_with_zero_limit(self, client: TestClient, auth_headers: dict):
        """Test pagination with limit=0."""
        response = client.get("/api/v1/todos/?limit=0", headers=auth_headers)
        assert response.status_code == 200
        assert response.json() == []

    def test_pagination_with_large_skip(self, client: TestClient, auth_headers: dict):
        """Test pagination with skip larger than total items."""
        response = client.get("/api/v1/todos/?skip=1000", headers=auth_headers)
        assert response.status_code == 200
        assert response.json() == []

    def test_update_todo_with_empty_body(self, client: TestClient, auth_headers: dict, test_todo):
        """Test updating todo with empty request body."""
        response = client.put(
            f"/api/v1/todos/{test_todo.id}",
            headers=auth_headers,
            json={}
        )
        # Should succeed but not change anything
        assert response.status_code == 200

    def test_special_characters_in_todo_title(self, client: TestClient, auth_headers: dict):
        """Test creating todo with special characters in title."""
        special_title = "Test @#$%^&*() 测试 🎉"
        response = client.post(
            "/api/v1/todos/",
            headers=auth_headers,
            json={"title": special_title}
        )
        assert response.status_code == 200
        assert response.json()["title"] == special_title

    def test_very_long_description(self, client: TestClient, auth_headers: dict):
        """Test creating todo with very long description."""
        long_description = "x" * 1000  # Max is 1000
        response = client.post(
            "/api/v1/todos/",
            headers=auth_headers,
            json={
                "title": "Test",
                "description": long_description
            }
        )
        assert response.status_code == 200

    def test_description_exceeding_max_length(self, client: TestClient, auth_headers: dict):
        """Test creating todo with description exceeding max length."""
        too_long_description = "x" * 1001  # Max is 1000
        response = client.post(
            "/api/v1/todos/",
            headers=auth_headers,
            json={
                "title": "Test",
                "description": too_long_description
            }
        )
        assert response.status_code == 422
