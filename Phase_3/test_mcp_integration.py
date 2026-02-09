"""
Test MCP Server Integration

Simple test script to verify MCP server and tools are working correctly.
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.database.connection import get_session_context, init_db
from src.mcp_server.server import MCPServer
from loguru import logger


async def test_mcp_server():
    """Test MCP server and all tools"""

    logger.info("=== Testing MCP Server Integration ===")

    # Initialize database
    logger.info("Initializing database...")
    init_db()

    # Create session
    with get_session_context() as session:
        # Initialize MCP server
        logger.info("Initializing MCP server...")
        mcp_server = MCPServer(session)

        # List available tools
        tools = mcp_server.list_tools()
        logger.info(f"Available tools: {tools}")
        assert len(tools) == 6, f"Expected 6 tools, got {len(tools)}"

        # Test user ID (use a test user from Phase 2)
        test_user_id = 1  # Adjust based on your Phase 2 database

        logger.info("\n--- Test 1: List Tasks ---")
        try:
            result = await mcp_server.execute_tool("list_tasks", user_id=test_user_id)
            logger.info(f"Result: {result}")
            logger.success("✓ list_tasks works")
        except Exception as e:
            logger.error(f"✗ list_tasks failed: {e}")

        logger.info("\n--- Test 2: Create Task ---")
        try:
            result = await mcp_server.execute_tool(
                "create_task",
                user_id=test_user_id,
                title="Test Task from MCP",
                description="This is a test task created via MCP server"
            )
            logger.info(f"Result: {result}")
            task_id = result["task"]["id"]
            logger.success(f"✓ create_task works (created task {task_id})")
        except Exception as e:
            logger.error(f"✗ create_task failed: {e}")
            return

        logger.info("\n--- Test 3: Get Task ---")
        try:
            result = await mcp_server.execute_tool(
                "get_task",
                user_id=test_user_id,
                task_id=task_id
            )
            logger.info(f"Result: {result}")
            logger.success("✓ get_task works")
        except Exception as e:
            logger.error(f"✗ get_task failed: {e}")

        logger.info("\n--- Test 4: Update Task ---")
        try:
            result = await mcp_server.execute_tool(
                "update_task",
                user_id=test_user_id,
                task_id=task_id,
                title="Updated Test Task"
            )
            logger.info(f"Result: {result}")
            logger.success("✓ update_task works")
        except Exception as e:
            logger.error(f"✗ update_task failed: {e}")

        logger.info("\n--- Test 5: Toggle Completion ---")
        try:
            result = await mcp_server.execute_tool(
                "toggle_task_completion",
                user_id=test_user_id,
                task_id=task_id
            )
            logger.info(f"Result: {result}")
            logger.success("✓ toggle_task_completion works")
        except Exception as e:
            logger.error(f"✗ toggle_task_completion failed: {e}")

        logger.info("\n--- Test 6: Delete Task ---")
        try:
            result = await mcp_server.execute_tool(
                "delete_task",
                user_id=test_user_id,
                task_id=task_id
            )
            logger.info(f"Result: {result}")
            logger.success("✓ delete_task works")
        except Exception as e:
            logger.error(f"✗ delete_task failed: {e}")

        logger.info("\n=== All Tests Complete ===")


if __name__ == "__main__":
    asyncio.run(test_mcp_server())
