"""
Security utilities and configurations for the application.
"""
import os
from typing import List
from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

# Security configurations
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "*").split(",")
MAX_LOGIN_ATTEMPTS = int(os.getenv("MAX_LOGIN_ATTEMPTS", "5"))
LOGIN_ATTEMPT_WINDOW = int(os.getenv("LOGIN_ATTEMPT_WINDOW", "15"))  # minutes


class SecurityHeaders:
    """
    Security headers middleware configuration.
    """
    @staticmethod
    def get_headers() -> dict:
        return {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "X-XSS-Protection": "1; mode=block",
            "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            "Content-Security-Policy": "default-src 'self'",
            "Referrer-Policy": "strict-origin-when-cross-origin",
            "Permissions-Policy": "geolocation=(), microphone=(), camera=()"
        }


class RateLimiter:
    """
    Simple in-memory rate limiter for authentication attempts.
    In production, use Redis or similar for distributed rate limiting.
    """
    def __init__(self):
        self.attempts = {}  # {identifier: [(timestamp, success), ...]}

    def check_rate_limit(self, identifier: str) -> tuple[bool, int]:
        """
        Check if identifier has exceeded rate limit.
        Returns (is_allowed, remaining_attempts)
        """
        now = datetime.utcnow()
        window_start = now - timedelta(minutes=LOGIN_ATTEMPT_WINDOW)

        # Clean old attempts
        if identifier in self.attempts:
            self.attempts[identifier] = [
                (ts, success) for ts, success in self.attempts[identifier]
                if ts > window_start
            ]

        # Count failed attempts in window
        failed_attempts = sum(
            1 for ts, success in self.attempts.get(identifier, [])
            if not success
        )

        remaining = MAX_LOGIN_ATTEMPTS - failed_attempts
        is_allowed = failed_attempts < MAX_LOGIN_ATTEMPTS

        return is_allowed, max(0, remaining)

    def record_attempt(self, identifier: str, success: bool):
        """Record a login attempt."""
        if identifier not in self.attempts:
            self.attempts[identifier] = []

        self.attempts[identifier].append((datetime.utcnow(), success))

        # Log security event
        if not success:
            logger.warning(f"Failed login attempt for: {identifier}")
        else:
            logger.info(f"Successful login for: {identifier}")

    def reset_attempts(self, identifier: str):
        """Reset attempts for an identifier."""
        if identifier in self.attempts:
            del self.attempts[identifier]


# Global rate limiter instance
rate_limiter = RateLimiter()


def validate_request_origin(request: Request, allowed_origins: List[str]) -> bool:
    """
    Validate request origin against allowed origins.
    """
    origin = request.headers.get("origin")
    if not origin:
        return True  # Allow requests without origin header

    if "*" in allowed_origins:
        return True

    return origin in allowed_origins


def sanitize_error_message(error: str, include_details: bool = False) -> str:
    """
    Sanitize error messages to prevent information leakage.
    """
    if not include_details:
        # Generic error messages for production
        generic_messages = {
            "user": "Invalid credentials",
            "password": "Invalid credentials",
            "token": "Authentication failed",
            "database": "Service temporarily unavailable"
        }

        for key, message in generic_messages.items():
            if key.lower() in error.lower():
                return message

    return error
