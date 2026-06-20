"""FastAPI application entry point for Enterprise Customer Support AI."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import create_router
from app.config import get_settings
from app.logging_config import get_logger, setup_logging
from app.memory.manager import MemoryManager
from app.services.agent import SupportAgent
from app.vectorstore.store import VectorStoreManager

logger = get_logger(__name__)

# Module-level singletons initialized during lifespan
_vectorstore_manager: VectorStoreManager = None  # type: ignore[assignment]
_memory_manager: MemoryManager = None  # type: ignore[assignment]
_support_agent: SupportAgent = None  # type: ignore[assignment]


def get_support_agent() -> SupportAgent:
    """Return the global SupportAgent singleton."""
    return _support_agent


def get_memory_manager() -> MemoryManager:
    """Return the global MemoryManager singleton."""
    return _memory_manager


def get_vectorstore_manager() -> VectorStoreManager:
    """Return the global VectorStoreManager singleton."""
    return _vectorstore_manager


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifecycle: initialize services on startup, cleanup on shutdown."""
    global _vectorstore_manager, _memory_manager, _support_agent
    setup_logging()
    settings = get_settings()
    settings.validate()

    logger.info("Initializing Enterprise Customer Support AI...")
    _vectorstore_manager = VectorStoreManager()
    _memory_manager = MemoryManager()
    _support_agent = SupportAgent(
        vectorstore_manager=_vectorstore_manager,
        memory_manager=_memory_manager,
    )
    logger.info("Knowledge bases loaded: %s", _vectorstore_manager.list_available_kbs())
    logger.info("Application ready. Model: %s", settings.OLLAMA_MODEL)
    yield
    logger.info("Shutting down...")


app = FastAPI(
    title="Enterprise Customer Support AI",
    version="1.0.0",
    description="AI-powered enterprise customer support system using RAG and LLM.",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

router = create_router(
    support_agent=lambda: get_support_agent(),
    memory_manager=lambda: get_memory_manager(),
    vectorstore_manager=lambda: get_vectorstore_manager(),
)
app.include_router(router)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Global exception handler returning consistent JSON errors."""
    logger.exception("Unhandled exception: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)},
    )
