from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from app.database import get_db
from app.models import User
from app.schemas import User as UserSchema
from app.auth import get_current_active_user, get_password_hash

router = APIRouter()


@router.get("/users/me", response_model=UserSchema)
def read_users_me(current_user: User = Depends(get_current_active_user)):
    return current_user