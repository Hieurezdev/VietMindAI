"""Knowledge base request schemas."""
from pydantic import BaseModel


class KnowledgeCreateRequest(BaseModel):
    title: str
    content: str
    category: str
    source: str
