"""
Chat API Router

Handles chat requests and responses using OpenAI agent.
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from loguru import logger
from sqlmodel import Session

from src.database.connection import get_session
from src.mcp_server.server import MCPServer
from src.conversation.manager import ConversationManager
from src.agent.agent import TodoAgent

router = APIRouter()


class ChatRequest(BaseModel):
    """Chat request model"""
    user_id: int  # Changed to int to match Phase 2 user IDs
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Chat response model"""
    response: str
    conversation_id: str
    actions_taken: List[str]


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    session: Session = Depends(get_session)
):
    """
    Process chat message and return AI response using OpenAI agent

    Args:
        request: Chat request with user_id, message, and optional conversation_id
        session: Database session

    Returns:
        ChatResponse with AI-generated response and conversation details
    """
    logger.info(f"Chat request from user {request.user_id}: {request.message}")

    try:
        # Initialize conversation manager
        conv_manager = ConversationManager(session)

        # Get or create conversation
        if request.conversation_id:
            try:
                conversation_id = UUID(request.conversation_id)
                conversation = conv_manager.get_conversation(conversation_id)
                if not conversation:
                    raise ValueError("Conversation not found")
            except (ValueError, AttributeError):
                # Create new conversation if invalid ID
                conversation = conv_manager.create_conversation(str(request.user_id))
        else:
            # Create new conversation
            conversation = conv_manager.create_conversation(str(request.user_id))

        # Get conversation history for context
        history = conv_manager.get_conversation_history(conversation.id, limit=10)
        conversation_history = [
            {
                "role": msg.role,
                "content": msg.content
            }
            for msg in history
        ]

        # Save user message
        conv_manager.add_message(conversation.id, "user", request.message)

        # Initialize MCP server and OpenAI agent
        mcp_server = MCPServer(session)
        agent = TodoAgent(mcp_server)

        # Process message with OpenAI agent
        result = await agent.process_message(
            user_id=request.user_id,
            message=request.message,
            conversation_history=conversation_history
        )

        response_text = result["response"]
        actions_taken = result["actions_taken"]

        # Save assistant response
        conv_manager.add_message(conversation.id, "assistant", response_text)

        return ChatResponse(
            response=response_text,
            conversation_id=str(conversation.id),
            actions_taken=actions_taken
        )

    except Exception as e:
        logger.error(f"Chat processing failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
