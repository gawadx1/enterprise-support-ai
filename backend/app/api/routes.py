"""FastAPI route definitions for the Enterprise Customer Support AI."""

from typing import Any, Callable, Dict

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.exceptions import KnowledgeBaseError, LLMServiceError
from app.logging_config import get_logger
from app.models.schemas import (
    AdminStatsResponse,
    ChatRequest,
    ChatResponse,
    ClearSessionRequest,
    HealthResponse,
    TicketRequest,
    TicketResponse,
    WarrantyRequest,
    WarrantyResponse,
)
from app.tools.ticket import create_ticket
from app.tools.warranty import check_warranty

logger = get_logger(__name__)


def create_router(
    support_agent: Callable,
    memory_manager: Callable,
    vectorstore_manager: Callable,
) -> APIRouter:
    """Create and configure the API router with all endpoints.

    Args:
        support_agent: Callable returning the SupportAgent instance.
        memory_manager: Callable returning the MemoryManager instance.
        vectorstore_manager: Callable returning the VectorStoreManager instance.

    Returns:
        Configured APIRouter instance.
    """
    router = APIRouter()
    settings = get_settings()

    @router.post(
        "/chat",
        response_model=ChatResponse,
        summary="Send a chat message",
        description="Process a user message through the AI support agent with RAG and tools.",
    )
    async def chat(request: ChatRequest) -> Dict[str, Any]:
        logger.info(
            "Chat request: session=%s, message='%s'",
            request.session_id,
            request.message[:50],
        )
        try:
            result = support_agent().process_message(
                session_id=request.session_id,
                message=request.message,
            )
            return result
        except HTTPException:
            raise
        except LLMServiceError as exc:
            logger.error("LLM service error: %s", exc)
            raise HTTPException(status_code=503, detail=str(exc))
        except KnowledgeBaseError as exc:
            logger.error("Knowledge base error: %s", exc)
            raise HTTPException(status_code=503, detail=str(exc))
        except Exception as exc:
            logger.exception("Unexpected error in chat endpoint: %s", exc)
            return ChatResponse(
                category="General",
                answer="I encountered an error processing your request. Please try again.",
                recommended_action="Try rephrasing your question or contact support.",
                ticket_required=True,
                sources=[],
            ).model_dump()

    @router.post(
        "/create-ticket",
        response_model=TicketResponse,
        summary="Create a support ticket",
    )
    async def create_support_ticket(request: TicketRequest) -> Dict[str, str]:
        try:
            result = create_ticket(request.issue)
            logger.info("Ticket created via API: %s", result["ticket_id"])
            return TicketResponse(
                ticket_id=result["ticket_id"],
                status=result["status"],
            ).model_dump()
        except Exception as exc:
            logger.exception("Ticket creation failed")
            raise HTTPException(status_code=500, detail=str(exc))

    @router.post(
        "/check-warranty",
        response_model=WarrantyResponse,
        summary="Check product warranty",
    )
    async def warranty_check(request: WarrantyRequest) -> Dict[str, str]:
        try:
            info = check_warranty(request.product_name)
            return WarrantyResponse(
                product=request.product_name,
                warranty_info=info,
            ).model_dump()
        except Exception as exc:
            logger.exception("Warranty check failed")
            raise HTTPException(status_code=500, detail=str(exc))

    @router.get(
        "/health",
        response_model=HealthResponse,
        summary="Health check endpoint",
    )
    async def health() -> Dict[str, Any]:
        return HealthResponse(
            status="healthy",
            model=settings.OLLAMA_MODEL,
            knowledge_bases=list(settings.KNOWLEDGE_BASES.keys()),
            active_sessions=memory_manager().active_session_count(),
        ).model_dump()

    @router.get(
        "/admin/stats",
        response_model=AdminStatsResponse,
        summary="Admin statistics",
    )
    async def admin_stats() -> Dict[str, Any]:
        mgr = memory_manager()
        vsm = vectorstore_manager()
        return AdminStatsResponse(
            total_conversations=mgr.total_conversations(),
            active_sessions=mgr.active_session_count(),
            sessions=mgr.list_sessions(),
            knowledge_bases=vsm.list_available_kbs(),
        ).model_dump()

    @router.post(
        "/clear-session",
        summary="Clear a chat session",
    )
    async def clear_session(request: ClearSessionRequest) -> Dict[str, str]:
        memory_manager().clear_session(request.session_id)
        logger.info("Session cleared via API: %s", request.session_id)
        return {"status": "cleared", "session_id": request.session_id}

    return router
