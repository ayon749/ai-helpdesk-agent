
import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).with_name("memory.db")


class ConversationMemory:

    def __init__(self, db_path=DB_PATH):

        self.connection = sqlite3.connect(db_path)

        with self.connection:

            self.connection.execute("""
                CREATE TABLE IF NOT EXISTS conversation_turns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            self.connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_turns_session
                ON conversation_turns(session_id, id)
            """)


    def add_turn(
        self,
        session_id: str,
        question: str,
        answer: str
    ) -> None:

        with self.connection:

            self.connection.execute("""
                INSERT INTO conversation_turns (
                    session_id,
                    question,
                    answer
                )
                VALUES (?, ?, ?)
            """, (session_id, question, answer))


    def get_history(
        self,
        session_id: str,
        limit: int = 6
    ) -> list[dict]:

        if limit <= 0:
            return []

        rows = self.connection.execute("""
            SELECT question, answer
            FROM conversation_turns
            WHERE session_id = ?
            ORDER BY id DESC
            LIMIT ?
        """, (session_id, limit)).fetchall()

        messages = []

        for question, answer in reversed(rows):

            messages.append({
                "role": "user",
                "content": question
            })

            messages.append({
                "role": "assistant",
                "content": answer
            })

        return messages


    def clear_session(self, session_id: str) -> None:

        with self.connection:

            self.connection.execute("""
                DELETE FROM conversation_turns
                WHERE session_id = ?
            """, (session_id,))


    def close(self) -> None:

        self.connection.close()
