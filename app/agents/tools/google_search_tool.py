"""Google Custom Search tool."""
import logging
from typing import Dict, List

from googleapiclient.discovery import build
from langchain.tools import tool

from app.config.config import get_settings

logger = logging.getLogger(__name__)


@tool
def google_search(query: str, num_results: int = 5) -> List[Dict]:
    """
    Search Google for relevant information using Google Custom Search API.

    Args:
        query: Search query string
        num_results: Number of results to return (default 5)

    Returns:
        List of search results with title, link, and snippet
    """
    settings = get_settings()
    api_key = settings.google_api_key
    search_engine_id = settings.google_search_engine_id

    if not api_key or not search_engine_id:
        return [{
            "error": "Google API key or Search Engine ID not configured",
            "message": "Please set GOOGLE_API_KEY and GOOGLE_SEARCH_ENGINE_ID environment variables"
        }]

    try:
        service = build("customsearch", "v1", developerKey=api_key)
        result = service.cse().list(
            q=query,
            cx=search_engine_id,
            num=num_results
        ).execute()

        items = result.get("items", [])

        return [
            {
                "title": item.get("title"),
                "link": item.get("link"),
                "snippet": item.get("snippet"),
                "source": "google_search"
            }
            for item in items
        ]
    except Exception as e:
        # HttpError text contains the request URL, which includes the API key
        logger.error(
            "Google search failed: %s, status=%s", type(e).__name__, getattr(e, "status_code", None)
        )
        return [{"error": "Google search failed"}]
