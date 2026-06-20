"""Conversation memory management using LangChain."""

from typing import Dict, List

from langchain.memory import ConversationBufferMemory

from app.logging_config import get_logger

logger = get_logger(__name__)


class MemoryManager:
    """Manages in-memory conversation sessions with LangChain buffer memory."""

    def __init__(self) -> None:
        self.sessions: Dict[str, ConversationBufferMemory] = {}

    def get_or_create_session(self, session_id: str) -> ConversationBufferMemory:
        """Retrieve existing session or create a new one."""
        if session_id not in self.sessions:
            self.sessions[session_id] = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True,
            )
            logger.info("Created new session: %s", session_id)
        return self.sessions[session_id]

    def add_message(self, session_id: str, user_message: str, ai_message: str) -> None:
        """Store a user-AI message pair in session history."""
        memory = self.get_or_create_session(session_id)
        memory.chat_memory.add_user_message(user_message)
        memory.chat_memory.add_ai_message(ai_message)
        logger.debug("Added message pair to session: %s", session_id)

    def get_history(self, session_id: str) -> List:
        """Return raw message list for a session."""
        memory = self.get_or_create_session(session_id)
        return memory.chat_memory.messages

    def get_history_text(self, session_id: str) -> str:
        """Return formatted conversation history as text."""
        messages = self.get_history(session_id)
        formatted = "\n".join(
            f"{'User' if msg.type == 'human' else 'Assistant'}: {msg.content}"
            for msg in messages
        )
        return formatted

    def clear_session(self, session_id: str) -> None:
        """Remove a session and its history."""
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info("Cleared session: %s", session_id)

    def active_session_count(self) -> int:
        """Return number of active sessions."""
        return len(self.sessions)

    def total_conversations(self) -> int:
        """Return total conversation turns across all sessions."""
        return sum(
            len(memory.chat_memory.messages) // 2 for memory in self.sessions.values()
        )

    def list_sessions(self) -> List[str]:
        """Return list of active session IDs."""
        return list(self.sessions.keys())
