"""Core AI support agent using LangChain, RAG, and Ollama."""

from typing import Any, Dict, List

import httpx
from langchain.schema import SystemMessage
from langchain.tools import Tool
from langchain_ollama import ChatOllama

from app.config import get_settings
from app.exceptions import LLMServiceError
from app.logging_config import get_logger
from app.memory.manager import MemoryManager
from app.models.schemas import ChatResponse
from app.services.router import route_query
from app.tools.order_status import check_order_status
from app.tools.ticket import create_ticket
from app.tools.warranty import check_warranty
from app.vectorstore.store import VectorStoreManager

logger = get_logger(__name__)

ACTION_KEYWORDS: List[str] = [
    "contact",
    "visit",
    "try",
    "restart",
    "update",
    "reboot",
    "reinstall",
    "check",
    "download",
    "install",
]

TICKET_KEYWORDS: List[str] = [
    "ticket",
    "escalate",
    "technician",
    "repair",
    "replacement",
]


class SupportAgent:
    """AI-powered support agent with RAG, memory, and tool integration."""

    def __init__(
        self,
        vectorstore_manager: VectorStoreManager,
        memory_manager: MemoryManager,
    ) -> None:
        self.vectorstore_manager = vectorstore_manager
        self.memory_manager = memory_manager
        self.llm = self._build_llm()
        self.tools = self._create_tools()
        logger.info(
            "SupportAgent initialized with model: %s", get_settings().OLLAMA_MODEL
        )

    def _build_llm(self) -> ChatOllama:
        """Configure and return the ChatOllama LLM instance."""
        settings = get_settings()
        kwargs: Dict[str, Any] = {
            "base_url": settings.OLLAMA_BASE_URL,
            "model": settings.OLLAMA_MODEL,
            "temperature": 0.1,
        }
        if settings.OLLAMA_API_KEY:
            kwargs["http_client"] = httpx.Client(
                headers={"Authorization": f"Bearer {settings.OLLAMA_API_KEY}"}
            )
            logger.debug("Using API key authentication for Ollama")
        return ChatOllama(**kwargs)

    def _create_tools(self) -> List[Tool]:
        """Create and return the list of available support tools."""
        return [
            Tool(
                name="warranty_checker",
                func=check_warranty,
                description="Check warranty information for a product. Input: product name (e.g., 'Galaxy S25').",
            ),
            Tool(
                name="create_support_ticket",
                func=lambda x: create_ticket(x).get("ticket_id", "TKT-ERROR"),
                description="Create a support ticket for an issue. Input: issue description.",
            ),
            Tool(
                name="order_status_checker",
                func=check_order_status,
                description="Check order status. Input: order ID (e.g., 'ORD-2024-001').",
            ),
        ]

    def process_message(self, session_id: str, message: str) -> Dict[str, Any]:
        """Process a user message and return a structured response.

        Steps:
            1. Route the query to the appropriate knowledge base.
            2. Retrieve relevant context via similarity search.
            3. Build a system prompt with context and history.
            4. Invoke the LLM.
            5. Classify the response and store in memory.

        Args:
            session_id: Unique session identifier.
            message: User's input message.

        Returns:
            ChatResponse as a dictionary.

        Raises:
            LLMServiceError: If the LLM service is unreachable.
        """
        kb_name = route_query(message)
        store = self.vectorstore_manager.get_store(kb_name)
        kb_label = kb_name.capitalize()

        docs = []
        kb_available = True
        if store:
            docs = store.similarity_search(
                message, k=get_settings().SIMILARITY_SEARCH_K
            )
        else:
            kb_available = False

        context = "\n\n".join(doc.page_content for doc in docs) if docs else ""
        sources = list(
            set(
                doc.metadata.get("source", kb_name)
                for doc in docs
                if hasattr(doc, "metadata")
            )
        )

        history = self.memory_manager.get_history_text(session_id)

        system_prompt = self._build_prompt(kb_label, context, history, message)

        try:
            response = self.llm.invoke([SystemMessage(content=system_prompt)])
            answer = response.content if hasattr(response, "content") else str(response)
        except Exception as exc:
            logger.error("LLM invocation failed: %s", exc)
            raise LLMServiceError("Failed to get response from AI service") from exc

        needs_ticket = any(word in answer.lower() for word in TICKET_KEYWORDS)

        result = ChatResponse(
            category=kb_label if kb_available else "General",
            answer=answer,
            recommended_action=self._extract_action(answer),
            ticket_required=needs_ticket,
            sources=sources if sources else ([kb_name] if kb_available else []),
        )

        self.memory_manager.add_message(session_id, message, answer)
        logger.info(
            "Processed message for session '%s' -> category=%s, ticket=%s",
            session_id,
            result.category,
            result.ticket_required,
        )

        return result.model_dump()

    def _build_prompt(
        self, kb_label: str, context: str, history: str, message: str
    ) -> str:
        """Build the system prompt with context and conversation history."""
        context_block = context if context else "No relevant documents found."
        history_block = history if history else "No prior conversation."
        return f"""You are an enterprise customer support AI assistant for {kb_label}.

Knowledge Base: {kb_label}
Context from knowledge base:
{context_block}

Conversation history:
{history_block}

You have access to these tools:
- warranty_checker: Check warranty for a product
- create_support_ticket: Create a support ticket
- order_status_checker: Check order status

Current query: {message}

Respond with:
1. A helpful answer based on the context
2. A recommended action the user should take
3. Whether a support ticket is needed
4. Your response category ({kb_label})

If you don't know the answer, say so. If the context doesn't have enough info, use available tools to help."""

    def _extract_action(self, answer: str) -> str:
        """Extract a recommended action from the LLM answer."""
        for line in answer.split("\n"):
            lower = line.lower().strip()
            if any(word in lower for word in ACTION_KEYWORDS):
                return line.strip()
        return "Contact enterprise support for further assistance"
