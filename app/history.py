import os
import sqlite3
from datetime import datetime, timezone


DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "history.db")


class History:
    def __init__(self, db_path=None, max_entries=10):
        self.db_path = db_path or DB_PATH
        self.max_entries = max_entries
        self._init_db()

    def _init_db(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS dictations (
                    id               INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at       TEXT    NOT NULL,
                    raw_text         TEXT    NOT NULL,
                    cleaned_text     TEXT    NOT NULL,
                    duration_seconds REAL,
                    whisper_model    TEXT    NOT NULL DEFAULT 'whisper-1'
                )
            """)

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def add(self, raw_text, cleaned_text, duration_seconds=None, whisper_model="whisper-1"):
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO dictations (created_at, raw_text, cleaned_text, duration_seconds, whisper_model)
                   VALUES (?, ?, ?, ?, ?)""",
                (datetime.now(timezone.utc).isoformat(), raw_text, cleaned_text, duration_seconds, whisper_model),
            )
            conn.execute("""
                DELETE FROM dictations
                WHERE id NOT IN (
                    SELECT id FROM dictations ORDER BY created_at DESC LIMIT ?
                )
            """, (self.max_entries,))

    def get_recent(self):
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT cleaned_text, created_at FROM dictations ORDER BY created_at DESC LIMIT ?",
                (self.max_entries,),
            ).fetchall()
        return [{"cleaned_text": row[0], "created_at": row[1]} for row in rows]
