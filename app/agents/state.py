"""Shared LangGraph state."""
import operator
from typing import Annotated, Sequence, TypedDict

from langchain_core.messages import BaseMessage


class AgentState(TypedDict):
    """State of the agent."""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    user_id: str
    session_id: str
    query_type: str  # Detector verdict ("yes"/"no"), then the selected route
    conversation_history: Sequence[BaseMessage]  # Short-term memory
