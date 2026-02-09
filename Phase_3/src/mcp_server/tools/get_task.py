"""
Get Task Tool

MCP tool for retrieving a specific task by ID.
"""

from typing import Any, Dict
from sqlmodel import Session, select
from loguru import logger

from src.mcp_server.base_tool import BaseTool


class GetTaskTool(BaseTool):
    """Tool for retrieving a specific task"""

    def __init__(self, session: Session):
        """
        Initialize get task tool

        Args:
            session: Database session
        """
        super().__init__(
            name="get_task",
            description="Get a specific task by ID for a user"
        )
        self.session = session

    async def execute(self, user_id: str, task_id: int, **kwargs) -> Dict[str, Any]:
        """
        Execute get task operation

        Args:
            user_id: User identifier
            task_id: Task ID to retrieve
            **kwargs: Additional parameters

        Returns:
            Dict containing task object
        """
        self.validate_input(["user_id", "task_id"], {"user_id": user_id, "task_id": task_id})

        logger.info(f"Getting task {task_id} for user {user_id}")

        # Query database for task
        from src.models.phase2_models import Todo

        statement = select(Todo).where(
            Todo.id == task_id,
            Todo.owner_id == user_id
        )
        todo = self.session.exec(statement).first()

        if not todo:
            raise ValueError(f"Task {task_id} not found or does not belong to user {user_id}")

        # Convert to dict
        task = {
            "id": todo.id,
            "user_id": user_id,
            "title": todo.title,
            "description": todo.description,
            "completed": todo.completed,
            "due_date": todo.due_date.isoformat() if todo.due_date else None,
            "created_at": todo.created_at.isoformat() if todo.created_at else None,
            "updated_at": todo.updated_at.isoformat() if todo.updated_at else None,
        }

        return {"task": task}
