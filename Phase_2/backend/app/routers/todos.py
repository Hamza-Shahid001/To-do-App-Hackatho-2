from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List

from app.database import get_db
from app.models import Todo, User
from app.schemas import Todo as TodoSchema, TodoCreate, TodoUpdate
from app.auth import get_current_active_user

router = APIRouter()


@router.post("/todos/", response_model=TodoSchema)
def create_todo(
    todo: TodoCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    db_todo = Todo(**todo.dict(), owner_id=current_user.id)
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo


@router.get("/todos/", response_model=List[TodoSchema])
def read_todos(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    statement = select(Todo).where(Todo.owner_id == current_user.id).offset(skip).limit(limit)
    todos = db.exec(statement).all()
    return todos


@router.get("/todos/{todo_id}", response_model=TodoSchema)
def read_todo(
    todo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    statement = select(Todo).where(
        Todo.id == todo_id,
        Todo.owner_id == current_user.id
    )
    todo = db.exec(statement).first()
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo


@router.put("/todos/{todo_id}", response_model=TodoSchema)
def update_todo(
    todo_id: int,
    todo_update: TodoUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    statement = select(Todo).where(
        Todo.id == todo_id,
        Todo.owner_id == current_user.id
    )
    todo = db.exec(statement).first()
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")

    update_data = todo_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(todo, field, value)

    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@router.patch("/todos/{todo_id}/complete", response_model=TodoSchema)
def toggle_todo_completion(
    todo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Toggle the completion status of a todo.
    This endpoint provides a dedicated way to mark todos as complete/incomplete.
    """
    statement = select(Todo).where(
        Todo.id == todo_id,
        Todo.owner_id == current_user.id
    )
    todo = db.exec(statement).first()
    if todo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )

    # Toggle the completion status
    todo.completed = not todo.completed

    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@router.delete("/todos/{todo_id}")
def delete_todo(
    todo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    statement = select(Todo).where(
        Todo.id == todo_id,
        Todo.owner_id == current_user.id
    )
    todo = db.exec(statement).first()
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")

    db.delete(todo)
    db.commit()
    return {"message": "Todo deleted successfully"}