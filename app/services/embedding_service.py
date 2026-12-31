"""Gemini text embeddings."""
from google import genai

from app.config.config import get_settings

client = genai.Client(api_key=get_settings().google_api_key)


def get_embedding(text: str) -> list[float]:
    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text)
    return result.embeddings[0].values


def get_document_embedding(title: str, content: str) -> list[float]:
    """Embed a knowledge base document for vector search."""
    # shortcut: one vector per document and Gemini truncates long input, chunk when documents get long
    return get_embedding(f"{title}\n{content}")
