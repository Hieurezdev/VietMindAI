"""Chat and session endpoints."""
import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException

from app.agents.agent import process_message
from app.api.schemas.chat import ChatRequest, ChatResponse
from app.services.memory_service import memory_manager

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat endpoint - processes user messages through the LangGraph agent with conversation memory.

    The agent will automatically route to:
    - DASS21 score queries for mental health assessments
    - Parallel knowledge search (Google + MongoDB) for information queries
    - General conversation for other interactions

    Conversation history is maintained per session for context-aware responses.
    """
    try:
        response, session_id, query_type = await process_message(
            message=request.message,
            user_id=request.user_id if request.user_id else "default_user",
            session_id=request.session_id
        )

        return ChatResponse(
            response=response,
            user_id=request.user_id if request.user_id else "default_user",
            session_id=session_id,
            query_type=query_type,
            timestamp=datetime.utcnow()
        )
    except Exception as e:
        logger.exception("Error processing message")
        raise HTTPException(status_code=500, detail="Error processing message") from e


@router.get("/chat/history/{session_id}")
async def get_chat_history(session_id: str, limit: Optional[int] = None):
    """
    Get chat history for a specific session.

    Args:
        session_id: Session identifier
        limit: Optional limit on number of messages (defaults to last 10 for short-term memory)
    """
    try:
        if limit:
            messages = await memory_manager.get_recent_messages(session_id, limit)
        else:
            messages = await memory_manager.get_full_session_messages(session_id)

        return {
            "session_id": session_id,
            "messages": messages,
            "count": len(messages)
        }
    except Exception as e:
        logger.exception("Error fetching chat history")
        raise HTTPException(status_code=500, detail="Error fetching chat history") from e


@router.get("/chat/sessions/{user_id}")
async def get_user_sessions(user_id: str, limit: int = 10):
    """
    Get all chat sessions for a user.

    Args:
        user_id: User identifier
        limit: Maximum number of sessions to return
    """
    try:
        sessions = await memory_manager.get_session_history(user_id, limit)

        return {
            "user_id": user_id,
            "sessions": sessions,
            "count": len(sessions)
        }
    except Exception as e:
        logger.exception("Error fetching user sessions")
        raise HTTPException(status_code=500, detail="Error fetching user sessions") from e


@router.post("/chat/session/new")
async def create_new_session(user_id: str):
    """
    Create a new chat session for a user.

    Args:
        user_id: User identifier
    """
    try:
        session_id = await memory_manager.create_session(user_id)

        return {
            "status": "success",
            "session_id": session_id,
            "user_id": user_id
        }
    except Exception as e:
        logger.exception("Error creating session")
        raise HTTPException(status_code=500, detail="Error creating session") from e


@router.delete("/chat/session/{session_id}")
async def delete_session(session_id: str):
    """
    Delete a chat session and all its messages.

    Args:
        session_id: Session identifier
    """
    try:
        await memory_manager.delete_session(session_id)

        return {
            "status": "success",
            "message": f"Session {session_id} deleted successfully"
        }
    except Exception as e:
        logger.exception("Error deleting session")
        raise HTTPException(status_code=500, detail="Error deleting session") from e


@router.post("/chat/session/{session_id}/end")
async def end_session(session_id: str):
    """
    Mark a chat session as inactive (end the session).

    Args:
        session_id: Session identifier
    """
    try:
        await memory_manager.end_session(session_id)

        return {
            "status": "success",
            "message": f"Session {session_id} ended successfully"
        }
    except Exception as e:
        logger.exception("Error ending session")
        raise HTTPException(status_code=500, detail="Error ending session") from e
