"""
Conversation Model

SQLModel for storing conversation data.
"""

from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel
from uuid import UUID, uuid4


class Conversation(SQLModel, table=True):
    """Conversation model for storing chat conversations"""

    __tablename__ = "conversations"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: str = Field(index=True, nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        """Model configuration"""
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "user_id": "user123",
                "created_at": "2026-02-08T10:00:00",
                "updated_at": "2026-02-08T10:30:00",
            }
        }


class ConversationMessage(SQLModel, table=True):
    """Message model for storing individual messages in conversations"""

    __tablename__ = "conversation_messages"

    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: UUID = Field(foreign_key="conversations.id", index=True)
    role: str = Field(nullable=False)  # 'user' or 'assistant'
    content: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        """Model configuration"""
        json_schema_extra = {
            "example": {
                "id": 1,
                "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
                "role": "user",
                "content": "Show me my tasks",
                "created_at": "2026-02-08T10:00:00",
            }
        }
