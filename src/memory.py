import datetime
import sqlite3
from pathlib import Path
from zoneinfo import ZoneInfo
from langgraph.checkpoint.sqlite import SqliteSaver
from zoneinfo import ZoneInfo

ROOT_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT_DIR / "outputs"


class ConversationMemory:
    """
    SQLite-backed memory manager with human-readable session IDs
    and thread state history retrieval.
    """

    def __init__(self, thread_id: str = None):
        OUTPUT_DIR.mkdir(exist_ok=True)
        self.db_path = OUTPUT_DIR / "checkpoints.sqlite"

        # Connect to SQLite database
        self.conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self.checkpointer = SqliteSaver(self.conn)

        # Generate a human-readable thread ID if not provided (e.g., Session_20260720_1625)
        if thread_id:
            self.thread_id = thread_id
        else:
            # timestamp = datetime.datetime.now().strftime("%Y/%m/%d_%H:%M:%S")

            # Get the current time explicitly in India Standard Time (Asia/Kolkata)
            timestamp = datetime.datetime.now(ZoneInfo("Asia/Kolkata")).strftime(
                "%Y/%m/%d_%H:%M:%S"
            )
            self.thread_id = f"Session_{timestamp}"

    def get_config(self) -> dict:
        """Returns the LangGraph invocation config dictionary."""
        return {"configurable": {"thread_id": self.thread_id}}

    def get_checkpointer(self) -> SqliteSaver:
        """Returns the SqliteSaver checkpointer instance."""
        return self.checkpointer

    def list_sessions(self) -> list:
        """Returns a sorted list of all active session thread IDs stored in SQLite."""
        cursor = self.conn.cursor()
        try:
            cursor.execute(
                "SELECT DISTINCT thread_id FROM checkpoints ORDER BY thread_id DESC"
            )
            rows = cursor.fetchall()
            return [r[0] for r in rows if r[0]]
        except Exception:
            return []
