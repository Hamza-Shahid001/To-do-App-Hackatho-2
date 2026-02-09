"""
Unit tests for authentication endpoints.
Tests: registration, login, token refresh, password change, token verification.
"""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.models import User


@pytest.mark.auth
class TestUserRegistration:
    """Test user registration endpoint."""

    def test_register_user_success(self, client: TestClient):
        """Test successful user registration."""
        response = client.post(
            "/api/v1/register",
            json={
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "SecurePass123!"
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "newuser@example.com"
        assert "hashed_password" not in data
        assert data["is_active"] is True

    def test_register_duplicate_username(self, client: TestClient, test_user: User):
        """Test registration with duplicate username."""
        response = client.post(
            "/api/v1/register",
            json={
                "username": test_user.username,
                "email": "different@example.com",
                "password": "SecurePass123!"
            }
        )
        assert response.status_code == 400
        assert "Username already registered" in response.json()["detail"]

    def test_register_duplicate_email(self, client: TestClient, test_user: User):
        """Test registration with duplicate email."""
        response = client.post(
            "/api/v1/register",
            json={
                "username": "differentuser",
                "email": test_user.email,
                "password": "SecurePass123!"
            }
        )
        assert response.status_code == 400
        assert "Email already registered" in response.json()["detail"]

    def test_register_weak_password_too_short(self, client: TestClient):
        """Test registration with password too short."""
        response = client.post(
            "/api/v1/register",
            json={
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "Short1!"
            }
        )
        assert response.status_code == 400
        assert "at least 8 characters" in response.json()["detail"]

    def test_register_weak_password_no_uppercase(self, client: TestClient):
        """Test registration with no uppercase letter."""
        response = client.post(
            "/api/v1/register",
            json={
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "lowercase123!"
            }
        )
        assert response.status_code == 400
        assert "uppercase letter" in response.json()["detail"]

    def test_register_weak_password_no_lowercase(self, client: TestClient):
        """Test registration with no lowercase letter."""
        response = client.post(
            "/api/v1/register",
            json={
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "UPPERCASE123!"
            }
        )
        assert response.status_code == 400
        assert "lowercase letter" in response.json()["detail"]

    def test_register_weak_password_no_digit(self, client: TestClient):
        """Test registration with no digit."""
        response = client.post(
            "/api/v1/register",
            json={
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "NoDigits!"
            }
        )
        assert response.status_code == 400
        assert "digit" in response.json()["detail"]

    def test_register_weak_password_no_special(self, client: TestClient):
        """Test registration with no special character."""
        response = client.post(
            "/api/v1/register",
            json={
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "NoSpecial123"
            }
        )
        assert response.status_code == 400
        assert "special character" in response.json()["detail"]


@pytest.mark.auth
class TestLogin:
    """Test login endpoint."""

    def test_login_success_with_email(self, client: TestClient, test_user: User):
        """Test successful login with email."""
        response = client.post(
            "/api/v1/token",
            data={
                "username": test_user.email,
                "password": "TestPass123!"
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    def test_login_success_with_username(self, client: TestClient, test_user: User):
        """Test successful login with username."""
        response = client.post(
            "/api/v1/token",
            data={
                "username": test_user.username,
                "password": "TestPass123!"
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

    def test_login_wrong_password(self, client: TestClient, test_user: User):
        """Test login with wrong password."""
        response = client.post(
            "/api/v1/token",
            data={
                "username": test_user.email,
                "password": "WrongPassword123!"
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]

    def test_login_nonexistent_user(self, client: TestClient):
        """Test login with nonexistent user."""
        response = client.post(
            "/api/v1/token",
            data={
                "username": "nonexistent@example.com",
                "password": "TestPass123!"
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert response.status_code == 401

    def test_login_inactive_user(self, client: TestClient, inactive_user: User):
        """Test login with inactive user."""
        response = client.post(
            "/api/v1/token",
            data={
                "username": inactive_user.email,
                "password": "TestPass123!"
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert response.status_code == 401

    @pytest.mark.slow
    def test_login_rate_limiting(self, client: TestClient, test_user: User):
        """Test rate limiting on failed login attempts."""
        # Make 5 failed attempts
        for i in range(5):
            response = client.post(
                "/api/v1/token",
                data={
                    "username": test_user.email,
                    "password": "WrongPassword123!"
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            assert response.status_code == 401

        # 6th attempt should be rate limited
        response = client.post(
            "/api/v1/token",
            data={
                "username": test_user.email,
                "password": "WrongPassword123!"
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert response.status_code == 429
        assert "Too many" in response.json()["detail"]


@pytest.mark.auth
class TestTokenRefresh:
    """Test token refresh endpoint."""

    def test_refresh_token_success(self, client: TestClient, test_user: User):
        """Test successful token refresh."""
        # First login to get tokens
        login_response = client.post(
            "/api/v1/token",
            data={
                "username": test_user.email,
                "password": "TestPass123!"
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        refresh_token = login_response.json()["refresh_token"]

        # Refresh the token
        response = client.post(
            "/api/v1/refresh",
            json={"refresh_token": refresh_token}
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    def test_refresh_token_invalid(self, client: TestClient):
        """Test refresh with invalid token."""
        response = client.post(
            "/api/v1/refresh",
            json={"refresh_token": "invalid_token"}
        )
        assert response.status_code == 401
        assert "Invalid or expired" in response.json()["detail"]

    def test_refresh_token_with_access_token(self, client: TestClient, auth_token: str):
        """Test refresh with access token (should fail)."""
        response = client.post(
            "/api/v1/refresh",
            json={"refresh_token": auth_token}
        )
        assert response.status_code == 401


@pytest.mark.auth
class TestPasswordChange:
    """Test password change endpoint."""

    def test_change_password_success(self, client: TestClient, auth_headers: dict):
        """Test successful password change."""
        response = client.post(
            "/api/v1/change-password",
            headers=auth_headers,
            json={
                "current_password": "TestPass123!",
                "new_password": "NewSecurePass456!"
            }
        )
        assert response.status_code == 200
        assert "successfully" in response.json()["message"]

    def test_change_password_wrong_current(self, client: TestClient, auth_headers: dict):
        """Test password change with wrong current password."""
        response = client.post(
            "/api/v1/change-password",
            headers=auth_headers,
            json={
                "current_password": "WrongPassword123!",
                "new_password": "NewSecurePass456!"
            }
        )
        assert response.status_code == 400
        assert "incorrect" in response.json()["detail"].lower()

    def test_change_password_weak_new_password(self, client: TestClient, auth_headers: dict):
        """Test password change with weak new password."""
        response = client.post(
            "/api/v1/change-password",
            headers=auth_headers,
            json={
                "current_password": "TestPass123!",
                "new_password": "weak"
            }
        )
        assert response.status_code == 400

    def test_change_password_same_as_current(self, client: TestClient, auth_headers: dict):
        """Test password change with same password."""
        response = client.post(
            "/api/v1/change-password",
            headers=auth_headers,
            json={
                "current_password": "TestPass123!",
                "new_password": "TestPass123!"
            }
        )
        assert response.status_code == 400
        assert "different" in response.json()["detail"].lower()

    def test_change_password_unauthenticated(self, client: TestClient):
        """Test password change without authentication."""
        response = client.post(
            "/api/v1/change-password",
            json={
                "current_password": "TestPass123!",
                "new_password": "NewSecurePass456!"
            }
        )
        assert response.status_code == 401


@pytest.mark.auth
class TestTokenVerification:
    """Test token verification endpoint."""

    def test_verify_token_success(self, client: TestClient, auth_headers: dict, test_user: User):
        """Test successful token verification."""
        response = client.get("/api/v1/verify", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == test_user.username
        assert data["email"] == test_user.email

    def test_verify_token_invalid(self, client: TestClient):
        """Test verification with invalid token."""
        response = client.get(
            "/api/v1/verify",
            headers={"Authorization": "Bearer invalid_token"}
        )
        assert response.status_code == 401

    def test_verify_token_missing(self, client: TestClient):
        """Test verification without token."""
        response = client.get("/api/v1/verify")
        assert response.status_code == 401


@pytest.mark.auth
class TestLogout:
    """Test logout endpoint."""

    def test_logout_success(self, client: TestClient, auth_headers: dict):
        """Test successful logout."""
        response = client.post("/api/v1/logout", headers=auth_headers)
        assert response.status_code == 200
        assert "logged out" in response.json()["message"].lower()

    def test_logout_unauthenticated(self, client: TestClient):
        """Test logout without authentication."""
        response = client.post("/api/v1/logout")
        assert response.status_code == 401
