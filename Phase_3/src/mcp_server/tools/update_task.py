"""
Update Task Tool

MCP tool for updating task fields.
"""

from typing import Any, Dict, Optional
from datetime import datetime
from sqlmodel import Session
from loguru import logger

from src.mcp_server.base_tool import BaseTool


class UpdateTaskTool(BaseTool):
    """Tool for updating task fields"""

    def __init__(self, session: Session):
        """
        Initialize update task tool

        Args:
            session: Database session
        """
        super().__init__(
            name="update_task",
            description="Update fields of an existing task"
        )
        self.session = session

    async def execute(
        self,
        user_id: str,
        task_id: int,
        title: Optional[str] = None,
        description: Optional[str] = None,
        due_date: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute update task operation

        Args:
            user_id: User identifier
            task_id: Task ID to update
            title: New title (optional)
            description: New description (optional)
            due_date: New due date in ISO format (optional)
            **kwargs: Additional parameters

        Returns:
            Dict containing updated task object
        """
        self.validate_input(["user_id", "task_id"], {"user_id": user_id, "task_id": task_id})

        # Validate at least one field is being updated
        if not any([title, description, due_date]):
            raise ValueError("At least one field must be provided for update")

        # Validate title length if provided
        if title and len(title) > 200:
            raise ValueError("Title must be 200 characters or less")

        # Validate description length if provided
        if description and len(description) > 1000:
            raise ValueError("Description must be 1000 characters or less")

        # Validate due_date format if provided
        if due_date:
            try:
                datetime.fromisoformat(due_date)
            except ValueError:
                raise ValueError("Invalid due_date format. Use ISO 8601 format (YYYY-MM-DD)")

        logger.info(f"Updating task {task_id} for user {user_id}")

        # Query database for task
        from src.models.phase2_models import Todo
        from sqlmodel import select

        statement = select(Todo).where(
            Todo.id == task_id,
            Todo.owner_id == user_id
        )
        todo = self.session.exec(statement).first()

        if not todo:
            raise ValueError(f"Task {task_id} not found or does not belong to user {user_id}")

        # Update fields
        if title is not None:
            todo.title = title
        if description is not None:
            todo.description = description
        if due_date is not None:
            todo.due_date = datetime.fromisoformat(due_date)

        # Update timestamp
        todo.updated_at = datetime.utcnow()

        # Commit changes
        self.session.add(todo)
        self.session.commit()
        self.session.refresh(todo)

        # Convert to dict
        task = {
            "id": todo.id,
            "user_id": user_id,
            "title": todo.title,
            "description": todo.description,
            "due_date": todo.due_date.isoformat() if todo.due_date else None,
            "completed": todo.completed,
            "updated_at": todo.updated_at.isoformat() if todo.updated_at else None,
        }

        return {"task": task}
