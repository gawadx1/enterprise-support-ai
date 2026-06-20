"""Tests for the conversation memory manager."""

import pytest

from app.memory.manager import MemoryManager


class TestMemoryManager:
    """Test suite for MemoryManager session handling."""

    @pytest.fixture
    def manager(self) -> MemoryManager:
        return MemoryManager()

    def test_create_new_session(self, manager: MemoryManager) -> None:
        memory = manager.get_or_create_session("test-session")
        assert memory is not None
        assert manager.active_session_count() == 1

    def test_reuse_existing_session(self, manager: MemoryManager) -> None:
        m1 = manager.get_or_create_session("test-session")
        m2 = manager.get_or_create_session("test-session")
        assert m1 is m2
        assert manager.active_session_count() == 1

    def test_add_and_retrieve_messages(self, manager: MemoryManager) -> None:
        manager.add_message("s1", "Hello", "Hi there!")
        history = manager.get_history_text("s1")
        assert "User: Hello" in history
        assert "Assistant: Hi there!" in history

    def test_multiple_message_pairs(self, manager: MemoryManager) -> None:
        manager.add_message("s1", "Q1", "A1")
        manager.add_message("s1", "Q2", "A2")
        history = manager.get_history("s1")
        assert len(history) == 4

    def test_multiple_sessions(self, manager: MemoryManager) -> None:
        manager.add_message("s1", "Hello", "Hi")
        manager.add_message("s2", "Help", "Sure")
        assert manager.active_session_count() == 2
        assert manager.total_conversations() == 2

    def test_clear_session(self, manager: MemoryManager) -> None:
        manager.add_message("s1", "Hello", "Hi")
        assert manager.active_session_count() == 1
        manager.clear_session("s1")
        assert manager.active_session_count() == 0

    def test_clear_nonexistent_session(self, manager: MemoryManager) -> None:
        manager.clear_session("nonexistent")
        assert manager.active_session_count() == 0

    def test_list_sessions(self, manager: MemoryManager) -> None:
        manager.add_message("s1", "A", "B")
        manager.add_message("s2", "C", "D")
        sessions = manager.list_sessions()
        assert "s1" in sessions
        assert "s2" in sessions
        assert len(sessions) == 2

    def test_total_conversations_empty(self, manager: MemoryManager) -> None:
        assert manager.total_conversations() == 0

    def test_get_history_text_empty_session(self, manager: MemoryManager) -> None:
        text = manager.get_history_text("new-session")
        assert text == ""

    def test_get_history_empty_session(self, manager: MemoryManager) -> None:
        messages = manager.get_history("new-session")
        assert messages == []
