"""
Alternative API router that matches sp_tasks.md specification pattern.
This router uses the pattern: /api/{user_id}/tasks

Note: This is provided for spec compliance, but the main router (/api/v1/todos/)
is more secure as it derives user_id from JWT token rather than URL parameter.

Usage: Include this router in main.py if spec-compliant URLs are required.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Path
from sqlmodel import Session, select
from typing import List

from app.database import get_db
from app.models import Todo, User
from app.schemas import Todo as TodoSchema, TodoCreate, TodoUpdate
from app.auth import get_current_active_user

router = APIRouter()


def verify_user_access(user_id: int, current_user: User) -> None:
    """
    Verify that the authenticated user matches the user_id in the URL.
    Prevents users from accessing other users' data.
    """
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to access this user's tasks"
        )


@router.get("/api/{user_id}/tasks", response_model=List[TodoSchema], tags=["tasks-spec"])
def list_user_tasks(
    user_id: int = Path(..., description="User ID"),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    List all tasks for a specific user.
    Spec-compliant endpoint: GET /api/{user_id}/tasks
    """
    verify_user_access(user_id, current_user)

    statement = select(Todo).where(Todo.owner_id == user_id).offset(skip).limit(limit)
    tasks = db.exec(statement).all()
    return tasks


@router.post("/api/{user_id}/tasks", response_model=TodoSchema, status_code=status.HTTP_201_CREATED, tags=["tasks-spec"])
def create_user_task(
    user_id: int = Path(..., description="User ID"),
    task: TodoCreate = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a new task for a specific user.
    Spec-compliant endpoint: POST /api/{user_id}/tasks
    """
    verify_user_access(user_id, current_user)

    db_task = Todo(**task.dict(), owner_id=user_id)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


@router.get("/api/{user_id}/tasks/{id}", response_model=TodoSchema, tags=["tasks-spec"])
def get_user_task(
    user_id: int = Path(..., description="User ID"),
    id: int = Path(..., description="Task ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get a specific task for a user.
    Spec-compliant endpoint: GET /api/{user_id}/tasks/{id}
    """
    verify_user_access(user_id, current_user)

    statement = select(Todo).where(
        Todo.id == id,
        Todo.owner_id == user_id
    )
    task = db.exec(statement).first()
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return task


@router.put("/api/{user_id}/tasks/{id}", response_model=TodoSchema, tags=["tasks-spec"])
def update_user_task(
    user_id: int = Path(..., description="User ID"),
    id: int = Path(..., description="Task ID"),
    task_update: TodoUpdate = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Update a specific task for a user.
    Spec-compliant endpoint: PUT /api/{user_id}/tasks/{id}
    """
    verify_user_access(user_id, current_user)

    statement = select(Todo).where(
        Todo.id == id,
        Todo.owner_id == user_id
    )
    task = db.exec(statement).first()
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    update_data = task_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.delete("/api/{user_id}/tasks/{id}", tags=["tasks-spec"])
def delete_user_task(
    user_id: int = Path(..., description="User ID"),
    id: int = Path(..., description="Task ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete a specific task for a user.
    Spec-compliant endpoint: DELETE /api/{user_id}/tasks/{id}
    """
    verify_user_access(user_id, current_user)

    statement = select(Todo).where(
        Todo.id == id,
        Todo.owner_id == user_id
    )
    task = db.exec(statement).first()
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    db.delete(task)
    db.commit()
    return {"message": "Task deleted successfully"}


@router.patch("/api/{user_id}/tasks/{id}/complete", response_model=TodoSchema, tags=["tasks-spec"])
def toggle_user_task_completion(
    user_id: int = Path(..., description="User ID"),
    id: int = Path(..., description="Task ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Toggle the completion status of a specific task.
    Spec-compliant endpoint: PATCH /api/{user_id}/tasks/{id}/complete
    """
    verify_user_access(user_id, current_user)

    statement = select(Todo).where(
        Todo.id == id,
        Todo.owner_id == user_id
    )
    task = db.exec(statement).first()
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Toggle the completion status
    task.completed = not task.completed

    db.add(task)
    db.commit()
    db.refresh(task)
    return task
