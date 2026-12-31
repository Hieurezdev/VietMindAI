"""Knowledge base search tools."""
import logging
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Optional

from langchain.tools import tool

from app.agents.tools.google_search_tool import google_search
from app.infra.db.session import sync_db
from app.services.embedding_service import get_embedding

logger = logging.getLogger(__name__)


@tool
def search_knowledge_base(query: str, category: Optional[str] = None, vector_search_index: str = "default", candidates: int = 10, limit: int = 8) -> List[Dict]:
    """
    Search knowledge base in MongoDB for relevant information.

    Args:
        query: Search query string
        category: Optional category filter (e.g., "mental_health", "coping_strategies")
        limit: Maximum number of results to return (default 5)

    Returns:
        List of relevant documents from knowledge base
    """
    collection = sync_db.knowledge_base

    try:
        query_vector = get_embedding(query)
        
        search_params = {
            "index": vector_search_index,
            "path": "embedding",
            "queryVector": query_vector,
            "limit": limit,
            "numCandidates": candidates
        }

        if category:
            search_params["filter"] = {"category": {"$eq": category}}

        vector_pipeline = [{"$vectorSearch": search_params}, {"$unset": "embedding"}]
        vector_results = list(collection.aggregate(vector_pipeline))
        
        for result in vector_results:
            result['_id'] = str(result['_id'])
            for date_field in ['created_at', 'updated_at']:
                if date_field in result and result[date_field]:
                    result[date_field] = result[date_field].isoformat()
                    
        return vector_results

    except Exception:
        logger.exception("Knowledge base search failed")
        return []


@tool
def parallel_knowledge_search(query: str, category: Optional[str] = None) -> Dict:
    """
    Search both Google and knowledge base in parallel for comprehensive results.
    This tool is used when user asks about knowledge or information.

    Args:
        query: Search query string
        category: Optional category filter for knowledge base

    Returns:
        Combined results from both Google and knowledge base
    """
    with ThreadPoolExecutor(max_workers=2) as executor:
        kb_future = executor.submit(search_knowledge_base.invoke, {"query": query, "category": category})
        google_future = executor.submit(google_search.invoke, {"query": query})
        kb_results = kb_future.result()
        google_results = google_future.result()

    return {
        "query": query,
        "knowledge_base_results": kb_results,
        "google_results": google_results,
        "total_results": len(kb_results) + len(google_results)
    }
