"""Custom exceptions for the Enterprise Customer Support AI application."""


class KnowledgeBaseError(Exception):
    """Raised when a knowledge base operation fails."""

    def __init__(self, message: str = "Knowledge base unavailable") -> None:
        self.message = message
        super().__init__(self.message)


class ToolExecutionError(Exception):
    """Raised when a support tool fails to execute."""

    def __init__(self, tool_name: str, message: str = "") -> None:
        self.tool_name = tool_name
        self.message = message or f"Tool '{tool_name}' execution failed"
        super().__init__(self.message)


class LLMServiceError(Exception):
    """Raised when the LLM service (Ollama) is unavailable or errors."""

    def __init__(self, message: str = "LLM service unavailable") -> None:
        self.message = message
        super().__init__(self.message)


class SessionNotFoundError(Exception):
    """Raised when a chat session is not found."""

    def __init__(self, session_id: str) -> None:
        self.session_id = session_id
        self.message = f"Session '{session_id}' not found"
        super().__init__(self.message)
