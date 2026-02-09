"""
Delete Task Tool

MCP tool for deleting tasks.
"""

from typing import Any, Dict
from sqlmodel import Session
from loguru import logger

from src.mcp_server.base_tool import BaseTool


class DeleteTaskTool(BaseTool):
    """Tool for deleting tasks"""

    def __init__(self, session: Session):
        """
        Initialize delete task tool

        Args:
            session: Database session
        """
        super().__init__(
            name="delete_task",
            description="Delete a task by ID"
        )
        self.session = session

    async def execute(self, user_id: str, task_id: int, **kwargs) -> Dict[str, Any]:
        """
        Execute delete task operation

        Args:
            user_id: User identifier
            task_id: Task ID to delete
            **kwargs: Additional parameters

        Returns:
            Dict containing success confirmation
        """
        self.validate_input(["user_id", "task_id"], {"user_id": user_id, "task_id": task_id})

        logger.info(f"Deleting task {task_id} for user {user_id}")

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

        # Delete task
        self.session.delete(todo)
        self.session.commit()

        return {
            "success": True,
            "message": f"Task {task_id} deleted successfully",
            "task_id": task_id,
        }
