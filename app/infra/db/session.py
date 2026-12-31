"""MongoDB clients and index initialization."""
import logging

from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

from app.config.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# Async client for FastAPI
motor_client = AsyncIOMotorClient(settings.mongodb_url)
async_db = motor_client[settings.database_name]

# Sync client for the synchronous agent tools
sync_client = MongoClient(settings.mongodb_url)
sync_db = sync_client[settings.database_name]


async def init_db():
    """Initialize MongoDB collections and indexes."""
    try:
        # Test connection first
        await motor_client.admin.command('ping')
        logger.info("Connected to MongoDB")

        # Create indexes for DASS21 scores
        await async_db.dass21_scores.create_index("user_id")
        await async_db.dass21_scores.create_index("assessment_date")

        # Create indexes for knowledge base
        await async_db.knowledge_base.create_index("title")
        await async_db.knowledge_base.create_index("category")
        # Create text index for full-text search
        await async_db.knowledge_base.create_index([("content", "text"), ("title", "text")])

        # Create indexes for chat sessions
        await async_db.chat_sessions.create_index("session_id", unique=True)
        await async_db.chat_sessions.create_index("user_id")
        await async_db.chat_sessions.create_index("last_activity")

        # Create indexes for chat messages
        await async_db.chat_messages.create_index("session_id")
        await async_db.chat_messages.create_index("user_id")
        await async_db.chat_messages.create_index("timestamp")
        await async_db.chat_messages.create_index([("session_id", 1), ("timestamp", 1)])

        logger.info("MongoDB initialized successfully with all indexes")
    except Exception:
        logger.exception("MongoDB initialization failed; check MONGODB_URL in .env")
        raise
