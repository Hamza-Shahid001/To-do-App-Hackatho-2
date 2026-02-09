"""
Test Chat API

Simple test script to verify chat API is working.
"""

import asyncio
import httpx
from loguru import logger


async def test_chat_api():
    """Test chat API endpoints"""

    base_url = "http://localhost:8001"

    logger.info("=== Testing Chat API ===")

    async with httpx.AsyncClient() as client:
        # Test health endpoint
        logger.info("\n--- Test 1: Health Check ---")
        try:
            response = await client.get(f"{base_url}/health")
            logger.info(f"Status: {response.status_code}")
            logger.info(f"Response: {response.json()}")
            logger.success("✓ Health check works")
        except Exception as e:
            logger.error(f"✗ Health check failed: {e}")
            return

        # Test root endpoint
        logger.info("\n--- Test 2: Root Endpoint ---")
        try:
            response = await client.get(f"{base_url}/")
            logger.info(f"Status: {response.status_code}")
            logger.info(f"Response: {response.json()}")
            logger.success("✓ Root endpoint works")
        except Exception as e:
            logger.error(f"✗ Root endpoint failed: {e}")

        # Test tools list
        logger.info("\n--- Test 3: List Tools ---")
        try:
            response = await client.get(f"{base_url}/api/tools")
            logger.info(f"Status: {response.status_code}")
            logger.info(f"Response: {response.json()}")
            logger.success("✓ Tools list works")
        except Exception as e:
            logger.error(f"✗ Tools list failed: {e}")

        # Test chat endpoint - list tasks
        logger.info("\n--- Test 4: Chat - List Tasks ---")
        try:
            response = await client.post(
                f"{base_url}/api/chat",
                json={
                    "user_id": 1,
                    "message": "list my tasks"
                }
            )
            logger.info(f"Status: {response.status_code}")
            logger.info(f"Response: {response.json()}")
            logger.success("✓ Chat list tasks works")
        except Exception as e:
            logger.error(f"✗ Chat list tasks failed: {e}")

        # Test chat endpoint - create task
        logger.info("\n--- Test 5: Chat - Create Task ---")
        try:
            response = await client.post(
                f"{base_url}/api/chat",
                json={
                    "user_id": 1,
                    "message": "add a task to test the chatbot"
                }
            )
            logger.info(f"Status: {response.status_code}")
            logger.info(f"Response: {response.json()}")
            logger.success("✓ Chat create task works")
        except Exception as e:
            logger.error(f"✗ Chat create task failed: {e}")

        logger.info("\n=== All Tests Complete ===")


if __name__ == "__main__":
    logger.info("Make sure the server is running: python src/main.py")
    logger.info("Starting tests in 2 seconds...")
    asyncio.run(asyncio.sleep(2))
    asyncio.run(test_chat_api())
