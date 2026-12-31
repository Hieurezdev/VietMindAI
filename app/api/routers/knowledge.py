"""Knowledge base endpoints."""
import asyncio
import logging
from typing import Optional

from fastapi import APIRouter, HTTPException

from app.api.schemas.knowledge import KnowledgeCreateRequest
from app.core.domain.entities import KnowledgeBaseModel
from app.infra.db.session import async_db
from app.services.embedding_service import get_document_embedding

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/knowledge/create")
async def create_knowledge(request: KnowledgeCreateRequest):
    """Add a new document to the knowledge base."""
    try:
        knowledge_data = KnowledgeBaseModel(
            title=request.title,
            content=request.content,
            category=request.category,
            source=request.source,
            embedding=await asyncio.to_thread(
                get_document_embedding, request.title, request.content
            )
        )

        collection = async_db.knowledge_base
        result = await collection.insert_one(knowledge_data.dict())

        return {
            "status": "success",
            "id": str(result.inserted_id)
        }
    except Exception as e:
        logger.exception("Error creating knowledge base entry")
        raise HTTPException(status_code=500, detail="Error creating knowledge base entry") from e


@router.get("/knowledge/search")
async def search_knowledge(query: str, category: Optional[str] = None, limit: int = 5):
    """Search the knowledge base."""
    try:
        collection = async_db.knowledge_base

        # Build query
        search_query = {"$text": {"$search": query}}
        if category:
            search_query["category"] = category

        # Execute search
        cursor = collection.find(
            search_query,
            {"score": {"$meta": "textScore"}, "embedding": 0}
        ).sort([("score", {"$meta": "textScore"})]).limit(limit)

        results = await cursor.to_list(length=limit)

        # Convert ObjectId to string
        for result in results:
            result['_id'] = str(result['_id'])

        return {
            "query": query,
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        logger.exception("Error searching knowledge base")
        raise HTTPException(status_code=500, detail="Error searching knowledge base") from e
