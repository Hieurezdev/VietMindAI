"""Embed knowledge base documents saved without a vector. Run: python -m scripts.backfill_embeddings"""
from app.infra.db.session import sync_db
from app.services.embedding_service import get_document_embedding


def backfill_embeddings() -> int:
    """Embed every document whose embedding is null or missing; safe to rerun."""
    collection = sync_db.knowledge_base
    updated = 0
    for doc in list(collection.find({"embedding": None}, {"title": 1, "content": 1})):
        embedding = get_document_embedding(doc["title"], doc["content"])
        collection.update_one({"_id": doc["_id"]}, {"$set": {"embedding": embedding}})
        updated += 1
    return updated


if __name__ == "__main__":
    print(f"Embedded {backfill_embeddings()} documents")
