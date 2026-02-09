"""
Phase 3: AI Todo Chatbot (MCP-Based)

Main application entry point for the conversational todo chatbot.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
from contextlib import asynccontextmanager

from src.config import settings
from src.api.chat import router as chat_router
from src.database.connection import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager
    Handles startup and shutdown events
    """
    # Startup
    logger.info("Starting Todo Chatbot API...")
    logger.info("Initializing database tables...")
    try:
        init_db()
        logger.info("Database tables initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise

    yield

    # Shutdown
    logger.info("Shutting down Todo Chatbot API...")


# Initialize FastAPI application
app = FastAPI(
    title="Todo Chatbot API",
    description="AI-powered conversational interface for todo management",
    version="1.0.0",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat_router, prefix="/api", tags=["chat"])


@app.get("/")
async def root():
    """Root endpoint - health check"""
    return {
        "status": "healthy",
        "service": "Todo Chatbot API",
        "version": "1.0.0",
        "phase": 3,
        "mcp_tools": [
            "list_tasks",
            "create_task",
            "get_task",
            "update_task",
            "delete_task",
            "toggle_task_completion"
        ]
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok"}


@app.get("/api/tools")
async def list_tools():
    """List available MCP tools"""
    return {
        "tools": [
            {
                "name": "list_tasks",
                "description": "List all tasks for a user with optional filtering"
            },
            {
                "name": "create_task",
                "description": "Create a new task"
            },
            {
                "name": "get_task",
                "description": "Get a specific task by ID"
            },
            {
                "name": "update_task",
                "description": "Update task fields"
            },
            {
                "name": "delete_task",
                "description": "Delete a task"
            },
            {
                "name": "toggle_task_completion",
                "description": "Toggle task completion status"
            }
        ]
    }


if __name__ == "__main__":
    import uvicorn

    logger.info(f"Starting Todo Chatbot API on {settings.API_HOST}:{settings.API_PORT}")
    uvicorn.run(
        "src.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG,
    )
