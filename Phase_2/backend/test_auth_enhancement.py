"""
Test script for enhanced authentication system.
Run this script to verify all authentication features work correctly.
"""
import requests
import json
from typing import Optional

BASE_URL = "http://localhost:8000/api/v1"


class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'


def print_success(message: str):
    print(f"{Colors.GREEN}✓ {message}{Colors.END}")


def print_error(message: str):
    print(f"{Colors.RED}✗ {message}{Colors.END}")


def print_info(message: str):
    print(f"{Colors.BLUE}ℹ {message}{Colors.END}")


def print_warning(message: str):
    print(f"{Colors.YELLOW}⚠ {message}{Colors.END}")


def test_weak_password_registration():
    """Test that weak passwords are rejected."""
    print_info("Testing weak password rejection...")

    weak_passwords = [
        ("short", "Too short"),
        ("nouppercase123!", "No uppercase"),
        ("NOLOWERCASE123!", "No lowercase"),
        ("NoDigits!", "No digits"),
        ("NoSpecial123", "No special character")
    ]

    for password, reason in weak_passwords:
        response = requests.post(
            f"{BASE_URL}/register",
            json={
                "username": "testuser",
                "email": "test@example.com",
                "password": password
            }
        )

        if response.status_code == 400:
            print_success(f"Rejected weak password: {reason}")
        else:
            print_error(f"Failed to reject weak password: {reason}")


def test_user_registration() -> Optional[dict]:
    """Test user registration with strong password."""
    print_info("Testing user registration...")

    response = requests.post(
        f"{BASE_URL}/register",
        json={
            "username": "testuser123",
            "email": "testuser123@example.com",
            "password": "SecurePass123!"
        }
    )

    if response.status_code == 201:
        print_success("User registered successfully")
        return response.json()
    elif response.status_code == 400 and "already registered" in response.json().get("detail", ""):
        print_warning("User already exists (this is okay for testing)")
        return {"username": "testuser123", "email": "testuser123@example.com"}
    else:
        print_error(f"Registration failed: {response.json()}")
        return None


def test_login() -> Optional[dict]:
    """Test login and token generation."""
    print_info("Testing login...")

    response = requests.post(
        f"{BASE_URL}/token",
        data={
            "username": "testuser123@example.com",
            "password": "SecurePass123!"
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )

    if response.status_code == 200:
        tokens = response.json()
        if "access_token" in tokens and "refresh_token" in tokens:
            print_success("Login successful - received both tokens")
            return tokens
        else:
            print_error("Login response missing tokens")
            return None
    else:
        print_error(f"Login failed: {response.json()}")
        return None


def test_rate_limiting():
    """Test rate limiting on failed login attempts."""
    print_info("Testing rate limiting (5 failed attempts)...")

    for i in range(6):
        response = requests.post(
            f"{BASE_URL}/token",
            data={
                "username": "testuser123@example.com",
                "password": "WrongPassword123!"
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )

        if i < 5:
            if response.status_code == 401:
                print_success(f"Attempt {i+1}: Correctly rejected with 401")
            else:
                print_error(f"Attempt {i+1}: Unexpected status {response.status_code}")
        else:
            if response.status_code == 429:
                print_success("Attempt 6: Rate limit triggered (429)")
            else:
                print_error(f"Attempt 6: Expected 429, got {response.status_code}")


def test_token_verification(access_token: str):
    """Test token verification endpoint."""
    print_info("Testing token verification...")

    response = requests.get(
        f"{BASE_URL}/verify",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    if response.status_code == 200:
        user = response.json()
        print_success(f"Token verified - User: {user.get('username')}")
        return True
    else:
        print_error(f"Token verification failed: {response.status_code}")
        return False


def test_refresh_token(refresh_token: str) -> Optional[dict]:
    """Test refresh token endpoint."""
    print_info("Testing token refresh...")

    response = requests.post(
        f"{BASE_URL}/refresh",
        json={"refresh_token": refresh_token}
    )

    if response.status_code == 200:
        tokens = response.json()
        print_success("Token refreshed successfully")
        return tokens
    else:
        print_error(f"Token refresh failed: {response.json()}")
        return None


def test_password_change(access_token: str):
    """Test password change endpoint."""
    print_info("Testing password change...")

    # Try with wrong current password
    response = requests.post(
        f"{BASE_URL}/change-password",
        headers={"Authorization": f"Bearer {access_token}"},
        json={
            "current_password": "WrongPassword123!",
            "new_password": "NewSecurePass456!"
        }
    )

    if response.status_code == 400:
        print_success("Correctly rejected wrong current password")
    else:
        print_error("Failed to reject wrong current password")

    # Try with correct current password
    response = requests.post(
        f"{BASE_URL}/change-password",
        headers={"Authorization": f"Bearer {access_token}"},
        json={
            "current_password": "SecurePass123!",
            "new_password": "NewSecurePass456!"
        }
    )

    if response.status_code == 200:
        print_success("Password changed successfully")

        # Change it back
        requests.post(
            f"{BASE_URL}/change-password",
            headers={"Authorization": f"Bearer {access_token}"},
            json={
                "current_password": "NewSecurePass456!",
                "new_password": "SecurePass123!"
            }
        )
        print_info("Password changed back to original")
    else:
        print_error(f"Password change failed: {response.json()}")


def test_security_headers():
    """Test that security headers are present."""
    print_info("Testing security headers...")

    response = requests.get(f"{BASE_URL.replace('/api/v1', '')}/health")

    security_headers = [
        "x-content-type-options",
        "x-frame-options",
        "x-xss-protection",
        "strict-transport-security"
    ]

    found_headers = []
    for header in security_headers:
        if header in response.headers:
            found_headers.append(header)

    if len(found_headers) >= 3:
        print_success(f"Security headers present: {len(found_headers)}/{len(security_headers)}")
    else:
        print_warning(f"Some security headers missing: {len(found_headers)}/{len(security_headers)}")


def main():
    """Run all authentication tests."""
    print("\n" + "="*60)
    print("Enhanced Authentication System - Test Suite")
    print("="*60 + "\n")

    try:
        # Test 1: Weak password rejection
        test_weak_password_registration()
        print()

        # Test 2: User registration
        user = test_user_registration()
        if not user:
            print_error("Cannot continue without user registration")
            return
        print()

        # Test 3: Login
        tokens = test_login()
        if not tokens:
            print_error("Cannot continue without successful login")
            return
        print()

        # Test 4: Token verification
        test_token_verification(tokens["access_token"])
        print()

        # Test 5: Refresh token
        new_tokens = test_refresh_token(tokens["refresh_token"])
        print()

        # Test 6: Password change
        test_password_change(tokens["access_token"])
        print()

        # Test 7: Security headers
        test_security_headers()
        print()

        # Test 8: Rate limiting (do this last as it locks the account temporarily)
        print_warning("Testing rate limiting - this will temporarily lock the test account")
        test_rate_limiting()
        print()

        print("="*60)
        print_success("All tests completed!")
        print("="*60 + "\n")

    except requests.exceptions.ConnectionError:
        print_error("Cannot connect to server. Make sure the backend is running on http://localhost:8000")
    except Exception as e:
        print_error(f"Test failed with error: {str(e)}")


if __name__ == "__main__":
    main()
