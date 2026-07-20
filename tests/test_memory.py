import pytest
from pathlib import Path
from src.memory import ConversationMemory


def test_memory_default_session_id():
    """Test that a default session generates a valid formatted timestamp ID."""
    memory = ConversationMemory()
    assert memory.thread_id.startswith("Session_")
    assert len(memory.thread_id) > 10


def test_memory_custom_session_id():
    """Test that providing a custom thread ID retains the exact string."""
    custom_id = "Session_Test_Analytics_001"
    memory = ConversationMemory(thread_id=custom_id)
    assert memory.thread_id == custom_id


def test_memory_get_config():
    """Test that get_config returns a valid LangGraph configurable dictionary."""
    memory = ConversationMemory(thread_id="Session_Config_Test")
    config = memory.get_config()
    assert isinstance(config, dict)
    assert "configurable" in config
    assert config["configurable"]["thread_id"] == "Session_Config_Test"


def test_memory_list_sessions(tmp_path):
    """Test listing distinct stored thread IDs using an isolated temporary SQLite database."""
    test_db = tmp_path / "test_checkpoints.sqlite"

    memory = ConversationMemory(thread_id="Session_List_Test_A")
    # Redirect connection to temporary database for isolated test
    import sqlite3

    memory.conn = sqlite3.connect(str(test_db), check_same_thread=False)

    cursor = memory.conn.cursor()
    cursor.execute("CREATE TABLE checkpoints (thread_id TEXT, checkpoint_id TEXT)")
    cursor.execute(
        "INSERT INTO checkpoints (thread_id, checkpoint_id) VALUES ('Session_List_Test_A', 'chk_1')"
    )
    cursor.execute(
        "INSERT INTO checkpoints (thread_id, checkpoint_id) VALUES ('Session_List_Test_B', 'chk_2')"
    )
    memory.conn.commit()

    sessions = memory.list_sessions()
    assert "Session_List_Test_A" in sessions
    assert "Session_List_Test_B" in sessions
