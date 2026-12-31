"""Domain models for DASS21 scores, knowledge base, and chat."""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class DASS21ScoreModel(BaseModel):
    """Model for DASS21 assessment scores."""
    user_id: str
    depression_score: int
    anxiety_score: int
    stress_score: int
    total_score: int
    severity_level: str  # normal, mild, moderate, severe, extremely severe
    assessment_date: datetime = Field(default_factory=datetime.utcnow)
    notes: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user123",
                "depression_score": 12,
                "anxiety_score": 10,
                "stress_score": 15,
                "total_score": 37,
                "severity_level": "moderate",
                "assessment_date": "2025-12-17T10:00:00",
                "notes": "Initial assessment"
            }
        }


class KnowledgeBaseModel(BaseModel):
    """Model for knowledge base documents."""
    title: str
    content: str
    category: str
    source: str
    embedding: Optional[List[float]] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Understanding Depression",
                "content": "Depression is a common mental health condition...",
                "category": "mental_health",
                "source": "WHO Guidelines",
                "created_at": "2025-12-17T10:00:00"
            }
        }


class ChatSessionModel(BaseModel):
    """Model for chat sessions."""
    session_id: str
    user_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_activity: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "sess_123456",
                "user_id": "user123",
                "created_at": "2025-12-17T10:00:00",
                "last_activity": "2025-12-17T10:30:00",
                "is_active": True
            }
        }


class ChatMessageModel(BaseModel):
    """Model for individual chat messages."""
    session_id: str
    user_id: str
    role: str  # "user" or "assistant"
    content: str
    query_type: Optional[str] = None  # "dass21_query", "knowledge_search", "general"
    metadata: Optional[dict] = None  # Additional context like tool results
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "sess_123456",
                "user_id": "user123",
                "role": "user",
                "content": "How are my DASS21 scores?",
                "query_type": "dass21_query",
                "timestamp": "2025-12-17T10:00:00"
            }
        }


def classify_severity(total_score: int) -> str:
    """Map a total DASS21 score to a simplified severity level."""
    if total_score <= 20:
        return "normal"
    if total_score <= 40:
        return "mild"
    if total_score <= 60:
        return "moderate"
    if total_score <= 80:
        return "severe"
    return "extremely severe"
