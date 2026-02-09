"""
Base Tool Class

Provides common functionality for all MCP tools.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict
from loguru import logger


class BaseTool(ABC):
    """Base class for all MCP tools"""

    def __init__(self, name: str, description: str):
        """
        Initialize base tool

        Args:
            name: Tool name
            description: Tool description
        """
        self.name = name
        self.description = description

    @abstractmethod
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute the tool with given parameters

        Args:
            **kwargs: Tool-specific parameters

        Returns:
            Dict containing tool execution results
        """
        pass

    def validate_input(self, required_fields: list, kwargs: dict) -> None:
        """
        Validate required input fields

        Args:
            required_fields: List of required field names
            kwargs: Input parameters

        Raises:
            ValueError: If required fields are missing
        """
        missing = [field for field in required_fields if field not in kwargs]
        if missing:
            raise ValueError(f"Missing required fields: {', '.join(missing)}")

    async def __call__(self, **kwargs) -> Dict[str, Any]:
        """
        Call the tool (convenience method)

        Args:
            **kwargs: Tool parameters

        Returns:
            Tool execution results
        """
        logger.info(f"Executing tool: {self.name}")
        try:
            result = await self.execute(**kwargs)
            logger.info(f"Tool {self.name} executed successfully")
            return result
        except Exception as e:
            logger.error(f"Tool {self.name} execution failed: {str(e)}")
            raise
