"""
Authentication Middleware

Handles authentication and authorization for API requests.
"""

from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from loguru import logger


security = HTTPBearer()


async def verify_token(credentials: HTTPAuthorizationCredentials) -> str:
    """
    Verify authentication token and return user_id

    Args:
        credentials: HTTP authorization credentials

    Returns:
        User ID if token is valid

    Raises:
        HTTPException: If token is invalid
    """
    token = credentials.credentials

    # TODO: Implement actual token verification
    # This is a placeholder implementation
    # In actual implementation:
    # 1. Verify token signature
    # 2. Check token expiration
    # 3. Extract user_id from token
    # 4. Verify user exists in database

    # Placeholder: Accept any token and extract user_id
    # In production, integrate with Phase 2 authentication
    logger.debug(f"Verifying token: {token[:10]}...")

    # For now, return a placeholder user_id
    # Replace with actual token verification
    return "user-from-token"


async def get_current_user(credentials: HTTPAuthorizationCredentials) -> str:
    """
    Get current user from authentication credentials

    Args:
        credentials: HTTP authorization credentials

    Returns:
        User ID

    Raises:
        HTTPException: If authentication fails
    """
    try:
        user_id = await verify_token(credentials)
        return user_id
    except Exception as e:
        logger.error(f"Authentication failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )


class AuthMiddleware:
    """Middleware for authentication"""

    async def __call__(self, request: Request, call_next):
        """
        Process request with authentication

        Args:
            request: FastAPI request
            call_next: Next middleware in chain

        Returns:
            Response from next middleware
        """
        # Skip authentication for health check endpoints
        if request.url.path in ["/", "/health"]:
            return await call_next(request)

        # TODO: Implement authentication check
        # For now, pass through all requests
        response = await call_next(request)
        return response
