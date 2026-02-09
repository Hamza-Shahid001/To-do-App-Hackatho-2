"""
Conversation Manager

Handles conversation storage and retrieval.
"""

from typing import List, Optional
from uuid import UUID
from sqlmodel import Session, select
from loguru import logger

from src.models.conversation import Conversation, ConversationMessage
from src.config import settings


class ConversationManager:
    """Manages conversation persistence and retrieval"""

    def __init__(self, session: Session):
        """
        Initialize conversation manager

        Args:
            session: Database session
        """
        self.session = session

    def create_conversation(self, user_id: str) -> Conversation:
        """
        Create a new conversation

        Args:
            user_id: User identifier

        Returns:
            Created conversation object
        """
        conversation = Conversation(user_id=user_id)
        self.session.add(conversation)
        self.session.commit()
        self.session.refresh(conversation)
        logger.info(f"Created conversation {conversation.id} for user {user_id}")
        return conversation

    def get_conversation(self, conversation_id: UUID) -> Optional[Conversation]:
        """
        Get conversation by ID

        Args:
            conversation_id: Conversation UUID

        Returns:
            Conversation object or None if not found
        """
        statement = select(Conversation).where(Conversation.id == conversation_id)
        conversation = self.session.exec(statement).first()
        return conversation

    def add_message(
        self, conversation_id: UUID, role: str, content: str
    ) -> ConversationMessage:
        """
        Add a message to a conversation

        Args:
            conversation_id: Conversation UUID
            role: Message role ('user' or 'assistant')
            content: Message content

        Returns:
            Created message object
        """
        message = ConversationMessage(
            conversation_id=conversation_id, role=role, content=content
        )
        self.session.add(message)
        self.session.commit()
        self.session.refresh(message)
        logger.debug(f"Added {role} message to conversation {conversation_id}")
        return message

    def get_conversation_history(
        self, conversation_id: UUID, limit: Optional[int] = None
    ) -> List[ConversationMessage]:
        """
        Get conversation message history

        Args:
            conversation_id: Conversation UUID
            limit: Maximum number of messages to retrieve (most recent)

        Returns:
            List of conversation messages
        """
        statement = (
            select(ConversationMessage)
            .where(ConversationMessage.conversation_id == conversation_id)
            .order_by(ConversationMessage.created_at.desc())
        )

        if limit is None:
            limit = settings.MAX_CONVERSATION_HISTORY

        statement = statement.limit(limit)

        messages = self.session.exec(statement).all()
        # Reverse to get chronological order
        return list(reversed(messages))

    def get_user_conversations(self, user_id: str) -> List[Conversation]:
        """
        Get all conversations for a user

        Args:
            user_id: User identifier

        Returns:
            List of conversations
        """
        statement = (
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
        )
        conversations = self.session.exec(statement).all()
        return list(conversations)
