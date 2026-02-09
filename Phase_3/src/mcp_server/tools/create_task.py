"""
Create Task Tool

MCP tool for creating new tasks.
"""

from typing import Any, Dict, Optional
from datetime import datetime
from sqlmodel import Session
from loguru import logger

from src.mcp_server.base_tool import BaseTool


class CreateTaskTool(BaseTool):
    """Tool for creating new tasks"""

    def __init__(self, session: Session):
        """
        Initialize create task tool

        Args:
            session: Database session
        """
        super().__init__(
            name="create_task",
            description="Create a new task for a user"
        )
        self.session = session

    async def execute(
        self,
        user_id: str,
        title: str,
        description: Optional[str] = None,
        due_date: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute create task operation

        Args:
            user_id: User identifier
            title: Task title (required)
            description: Task description (optional)
            due_date: Task due date in ISO format (optional)
            **kwargs: Additional parameters

        Returns:
            Dict containing created task object
        """
        self.validate_input(["user_id", "title"], {"user_id": user_id, "title": title})

        # Validate title length
        if len(title) > 200:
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

        logger.info(f"Creating task '{title}' for user {user_id}")

        # Parse due_date if provided
        due_date_obj = None
        if due_date:
            due_date_obj = datetime.fromisoformat(due_date)

        # Create new todo using Phase 2 model
        from src.models.phase2_models import Todo

        new_todo = Todo(
            title=title,
            description=description,
            due_date=due_date_obj,
            owner_id=user_id,
            completed=False,
        )

        # Add to database
        self.session.add(new_todo)
        self.session.commit()
        self.session.refresh(new_todo)

        # Convert to dict
        task = {
            "id": new_todo.id,
            "user_id": user_id,
            "title": new_todo.title,
            "description": new_todo.description,
            "due_date": new_todo.due_date.isoformat() if new_todo.due_date else None,
            "completed": new_todo.completed,
            "created_at": new_todo.created_at.isoformat() if new_todo.created_at else None,
        }

        return {"task": task}
