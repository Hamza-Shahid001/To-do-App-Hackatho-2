"""
Database Connection Module

Manages database connections and sessions.
Connects to Phase 2 database for todo operations.
"""

from sqlmodel import create_engine, Session, SQLModel
from src.config import settings
from loguru import logger


# Create database engine (connects to Phase 2 database)
engine = create_engine(
    settings.DATABASE_URL,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    echo=settings.DEBUG,
)


def get_session():
    """
    Get database session

    Yields:
        Session: SQLModel database session
    """
    with Session(engine) as session:
        yield session


def get_session_context():
    """
    Get database session as context manager

    Returns:
        Session: SQLModel database session
    """
    return Session(engine)


def init_db():
    """
    Initialize database tables for Phase 3
    (Conversations and messages only - Phase 2 tables already exist)
    """
    from src.models.conversation import Conversation, ConversationMessage

    # Create only Phase 3 tables (conversations and messages)
    # Phase 2 tables (users, todos) already exist
    SQLModel.metadata.create_all(engine, tables=[
        Conversation.__table__,
        ConversationMessage.__table__
    ])
    logger.info("Phase 3 database tables initialized")


logger.info("Database engine initialized")
