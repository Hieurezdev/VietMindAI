"""Root and health check endpoints."""
import logging
from datetime import datetime

from fastapi import APIRouter

from app.infra.db.session import async_db

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "VietMind AI - Agentic RAG API with Conversation Memory",
        "version": "1.0.0",
        "status": "running",
        "features": [
            "DASS21 score tracking",
            "Parallel knowledge search (Google + MongoDB)",
            "Conversation history and short-term memory",
            "LangGraph agent routing"
        ]
    }


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Test MongoDB connection
        await async_db.command("ping")
        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": datetime.utcnow()
        }
    except Exception:
        logger.exception("Health check failed")
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": "Database unavailable",
            "timestamp": datetime.utcnow()
        }
