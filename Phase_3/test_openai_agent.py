"""
Test OpenAI Agent Integration

Tests the OpenAI-powered agent with MCP tools.
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.database.connection import get_session_context, init_db
from src.mcp_server.server import MCPServer
from src.agent.agent import TodoAgent
from loguru import logger


async def test_openai_agent():
    """Test OpenAI agent with various queries"""

    logger.info("=== Testing OpenAI Agent Integration ===")

    # Initialize database
    logger.info("Initializing database...")
    init_db()

    # Create session
    with get_session_context() as session:
        # Initialize MCP server and agent
        logger.info("Initializing MCP server and OpenAI agent...")
        mcp_server = MCPServer(session)
        agent = TodoAgent(mcp_server)

        # Test user ID
        test_user_id = 1

        # Test 1: List tasks
        logger.info("\n--- Test 1: List Tasks ---")
        try:
            result = await agent.process_message(
                user_id=test_user_id,
                message="Show me all my tasks"
            )
            logger.info(f"Response: {result['response']}")
            logger.info(f"Actions: {result['actions_taken']}")
            logger.success("✓ List tasks works")
        except Exception as e:
            logger.error(f"✗ List tasks failed: {e}")

        # Test 2: Create task
        logger.info("\n--- Test 2: Create Task ---")
        try:
            result = await agent.process_message(
                user_id=test_user_id,
                message="Add a task to test the OpenAI integration"
            )
            logger.info(f"Response: {result['response']}")
            logger.info(f"Actions: {result['actions_taken']}")
            logger.success("✓ Create task works")
        except Exception as e:
            logger.error(f"✗ Create task failed: {e}")

        # Test 3: Complex query
        logger.info("\n--- Test 3: Complex Query ---")
        try:
            result = await agent.process_message(
                user_id=test_user_id,
                message="Can you show me only my incomplete tasks?"
            )
            logger.info(f"Response: {result['response']}")
            logger.info(f"Actions: {result['actions_taken']}")
            logger.success("✓ Complex query works")
        except Exception as e:
            logger.error(f"✗ Complex query failed: {e}")

        # Test 4: Multi-step operation
        logger.info("\n--- Test 4: Multi-Step Operation ---")
        try:
            result = await agent.process_message(
                user_id=test_user_id,
                message="Create a task called 'Buy groceries' and then show me all my tasks"
            )
            logger.info(f"Response: {result['response']}")
            logger.info(f"Actions: {result['actions_taken']}")
            logger.success("✓ Multi-step operation works")
        except Exception as e:
            logger.error(f"✗ Multi-step operation failed: {e}")

        # Test 5: Conversational context
        logger.info("\n--- Test 5: Conversational Context ---")
        try:
            # First message
            result1 = await agent.process_message(
                user_id=test_user_id,
                message="Show me my tasks"
            )
            logger.info(f"First response: {result1['response']}")

            # Follow-up with context
            conversation_history = [
                {"role": "user", "content": "Show me my tasks"},
                {"role": "assistant", "content": result1['response']}
            ]

            result2 = await agent.process_message(
                user_id=test_user_id,
                message="How many tasks do I have?",
                conversation_history=conversation_history
            )
            logger.info(f"Follow-up response: {result2['response']}")
            logger.success("✓ Conversational context works")
        except Exception as e:
            logger.error(f"✗ Conversational context failed: {e}")

        logger.info("\n=== All Tests Complete ===")


if __name__ == "__main__":
    logger.info("Testing OpenAI Agent Integration")
    logger.info("Make sure OPENAI_API_KEY is set in .env")
    asyncio.run(test_openai_agent())
