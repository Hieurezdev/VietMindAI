"""FastAPI backend for VietMind AI RAG system with chat history."""
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routers import chat, dass21, health, knowledge
from app.config.logging import configure_logging
from app.infra.db.session import init_db


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Initialize database on startup."""
    await init_db()
    yield


def create_app() -> FastAPI:
    configure_logging()

    app = FastAPI(
        title="VietMind AI - Agentic RAG API",
        description="API for DASS21 assessment and mental health knowledge search with conversation memory",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Update with specific origins in production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router)
    app.include_router(chat.router)
    app.include_router(dass21.router)
    app.include_router(knowledge.router)

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
