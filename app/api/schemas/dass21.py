"""DASS21 request schemas."""
from typing import Optional

from pydantic import BaseModel


class DASS21CreateRequest(BaseModel):
    user_id: str
    depression_score: int
    anxiety_score: int
    stress_score: int
    notes: Optional[str] = None


class DASS21UserCreateRequest(BaseModel):
    depression_score: int
    anxiety_score: int
    stress_score: int
    notes: Optional[str] = None
