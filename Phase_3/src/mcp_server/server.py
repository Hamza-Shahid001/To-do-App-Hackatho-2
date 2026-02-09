"""
MCP Server Implementation

Initializes and manages the MCP server with all todo operation tools.
"""

from loguru import logger
from sqlmodel import Session
from typing import Dict, Any

from src.mcp_server.tools.list_tasks import ListTasksTool
from src.mcp_server.tools.create_task import CreateTaskTool
from src.mcp_server.tools.get_task import GetTaskTool
from src.mcp_server.tools.update_task import UpdateTaskTool
from src.mcp_server.tools.delete_task import DeleteTaskTool
from src.mcp_server.tools.toggle_completion import ToggleTaskCompletionTool


class MCPServer:
    """MCP Server for todo operations"""

    def __init__(self, session: Session):
        """
        Initialize MCP server with database session

        Args:
            session: Database session for tool operations
        """
        self.session = session
        self.tools = {}
        self._initialize_tools()
        logger.info("MCP Server initialized with all tools")

    def _initialize_tools(self):
        """Initialize and register all MCP tools"""
        # Create tool instances
        tools = [
            ListTasksTool(self.session),
            CreateTaskTool(self.session),
            GetTaskTool(self.session),
            UpdateTaskTool(self.session),
            DeleteTaskTool(self.session),
            ToggleTaskCompletionTool(self.session),
        ]

        # Register each tool
        for tool in tools:
            self.register_tool(tool.name, tool)

    def register_tool(self, name: str, tool):
        """
        Register a tool with the MCP server

        Args:
            name: Tool name
            tool: Tool instance
        """
        self.tools[name] = tool
        logger.info(f"Registered tool: {name}")

    def get_tool(self, name: str):
        """
        Get a registered tool by name

        Args:
            name: Tool name

        Returns:
            Tool instance or None
        """
        return self.tools.get(name)

    def list_tools(self):
        """
        List all registered tools

        Returns:
            List of tool names
        """
        return list(self.tools.keys())

    async def execute_tool(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """
        Execute a tool by name

        Args:
            tool_name: Name of tool to execute
            **kwargs: Tool parameters

        Returns:
            Tool execution result

        Raises:
            ValueError: If tool not found
        """
        tool = self.get_tool(tool_name)
        if not tool:
            raise ValueError(f"Tool '{tool_name}' not found")

        logger.info(f"Executing tool: {tool_name}")
        result = await tool.execute(**kwargs)
        return result
