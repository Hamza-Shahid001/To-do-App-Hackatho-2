"""
List Tasks Tool

MCP tool for listing user's tasks with optional filtering.
"""

from typing import Any, Dict, List
from sqlmodel import Session, select
from loguru import logger

from src.mcp_server.base_tool import BaseTool
from src.models.phase2_models import Todo


class ListTasksTool(BaseTool):
    """Tool for listing tasks with optional filtering"""

    def __init__(self, session: Session):
        """
        Initialize list tasks tool

        Args:
            session: Database session
        """
        super().__init__(
            name="list_tasks",
            description="List all tasks for a user with optional filtering by completion status"
        )
        self.session = session

    async def execute(self, user_id: int, filter: str = "all", **kwargs) -> Dict[str, Any]:
        """
        Execute list tasks operation

        Args:
            user_id: User identifier (owner_id from Phase 2)
            filter: Filter type ('all', 'complete', 'incomplete')
            **kwargs: Additional parameters

        Returns:
            Dict containing list of tasks and count
        """
        self.validate_input(["user_id"], {"user_id": user_id})

        # Validate filter parameter
        valid_filters = ["all", "complete", "incomplete"]
        if filter not in valid_filters:
            raise ValueError(f"Invalid filter. Must be one of: {', '.join(valid_filters)}")

        logger.info(f"Listing {filter} tasks for user {user_id}")

        # Build query
        statement = select(Todo).where(Todo.owner_id == user_id)

        # Apply filter
        if filter == "complete":
            statement = statement.where(Todo.completed == True)
        elif filter == "incomplete":
            statement = statement.where(Todo.completed == False)

        # Execute query
        results = self.session.exec(statement).all()

        # Convert to dict format
        tasks = [
            {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "due_date": task.due_date.isoformat() if task.due_date else None,
                "created_at": task.created_at.isoformat() if task.created_at else None,
                "updated_at": task.updated_at.isoformat() if task.updated_at else None,
            }
            for task in results
        ]

        return {
            "tasks": tasks,
            "count": len(tasks),
            "filter": filter,
        }
