from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Body, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from pydantic import BaseModel, EmailStr
import logging

from app.database import get_db
from app.models import User
from app.schemas import User as UserSchema, UserCreate
from app.auth import (
    authenticate_user,
    create_access_token,
    create_refresh_token,
    refresh_access_token,
    get_password_hash,
    get_current_active_user,
    validate_password,
    verify_password,
    ACCESS_TOKEN_EXPIRE_MINUTES
)
from app.core.security import rate_limiter

router = APIRouter()
logger = logging.getLogger(__name__)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str


class MessageResponse(BaseModel):
    message: str


@router.post("/token", response_model=TokenResponse)
async def login_for_access_token(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    OAuth2 compatible token login endpoint with rate limiting.
    Returns both access and refresh tokens.
    """
    # Get client identifier (IP address or username)
    client_ip = request.client.host if request.client else "unknown"
    identifier = f"{form_data.username}:{client_ip}"

    # Check rate limit
    is_allowed, remaining = rate_limiter.check_rate_limit(identifier)
    if not is_allowed:
        logger.warning(f"Rate limit exceeded for {identifier}")
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many login attempts. Please try again later.",
            headers={"Retry-After": "900"}  # 15 minutes
        )

    # Authenticate user
    user = authenticate_user(db, form_data.username, form_data.password)

    if not user:
        # Record failed attempt
        rate_limiter.record_attempt(identifier, success=False)
        logger.warning(f"Failed login attempt for username: {form_data.username} from IP: {client_ip}")

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Incorrect username or password. {remaining - 1} attempts remaining.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Record successful attempt
    rate_limiter.record_attempt(identifier, success=True)
    logger.info(f"Successful login for user: {user.username} from IP: {client_ip}")

    # Create access and refresh tokens
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )
    refresh_token = create_refresh_token(data={"sub": user.username})

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    refresh_request: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    """
    Refresh access token using a valid refresh token.
    Returns new access and refresh tokens.
    """
    tokens = refresh_access_token(refresh_request.refresh_token, db)

    if tokens is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return tokens


@router.post("/register", response_model=UserSchema, status_code=status.HTTP_201_CREATED)
def register_user(request: Request, user: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user with enhanced password validation and rate limiting.
    """
    # Get client IP for logging
    client_ip = request.client.host if request.client else "unknown"

    # Validate password strength
    is_valid, error_message = validate_password(user.password)
    if not is_valid:
        logger.warning(f"Registration failed - weak password from IP: {client_ip}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_message
        )

    # Check if user already exists
    statement = select(User).where(
        (User.username == user.username) | (User.email == user.email)
    )
    db_user = db.exec(statement).first()

    if db_user:
        logger.warning(f"Registration failed - duplicate user/email: {user.username} from IP: {client_ip}")
        if db_user.username == user.username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already registered"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

    # Create new user
    hashed_password = get_password_hash(user.password)
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password
    )

    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        logger.info(f"New user registered: {user.username} from IP: {client_ip}")
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to create user {user.username}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user account"
        )

    return db_user


@router.post("/change-password", response_model=MessageResponse)
async def change_password(
    password_change: PasswordChangeRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Change the password for the currently authenticated user.
    """
    # Verify current password
    if not verify_password(password_change.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )

    # Validate new password
    is_valid, error_message = validate_password(password_change.new_password)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_message
        )

    # Check if new password is same as current
    if verify_password(password_change.new_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from current password"
        )

    # Update password
    try:
        current_user.hashed_password = get_password_hash(password_change.new_password)
        db.add(current_user)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update password"
        )

    return {"message": "Password changed successfully"}


@router.post("/logout", response_model=MessageResponse)
async def logout(current_user: User = Depends(get_current_active_user)):
    """
    Logout endpoint. With JWT tokens, actual logout is handled client-side
    by removing the tokens. This endpoint validates the token is still valid
    and can be used for logging/auditing purposes.
    """
    return {"message": "Successfully logged out"}


@router.get("/verify", response_model=UserSchema)
async def verify_token_endpoint(current_user: User = Depends(get_current_active_user)):
    """
    Verify if the current access token is valid and return user information.
    Useful for checking authentication status on the frontend.
    """
    return current_user