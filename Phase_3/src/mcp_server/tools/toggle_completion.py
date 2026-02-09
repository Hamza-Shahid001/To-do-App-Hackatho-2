"""
Toggle Task Completion Tool

MCP tool for toggling task completion status.
"""

from typing import Any, Dict
from datetime import datetime
from sqlmodel import Session
from loguru import logger

from src.mcp_server.base_tool import BaseTool


class ToggleTaskCompletionTool(BaseTool):
    """Tool for toggling task completion status"""

    def __init__(self, session: Session):
        """
        Initialize toggle completion tool

        Args:
            session: Database session
        """
        super().__init__(
            name="toggle_task_completion",
            description="Toggle the completion status of a task"
        )
        self.session = session

    async def execute(self, user_id: str, task_id: int, **kwargs) -> Dict[str, Any]:
        """
        Execute toggle completion operation

        Args:
            user_id: User identifier
            task_id: Task ID to toggle
            **kwargs: Additional parameters

        Returns:
            Dict containing updated task with new completion status
        """
        self.validate_input(["user_id", "task_id"], {"user_id": user_id, "task_id": task_id})

        logger.info(f"Toggling completion status for task {task_id}, user {user_id}")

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

        # Toggle completion status
        new_status = not todo.completed
        todo.completed = new_status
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
            "completed": todo.completed,
            "due_date": todo.due_date.isoformat() if todo.due_date else None,
            "updated_at": todo.updated_at.isoformat() if todo.updated_at else None,
        }

        return {
            "task": task,
            "new_status": new_status,
            "message": f"Task marked as {'complete' if new_status else 'incomplete'}",
        }
