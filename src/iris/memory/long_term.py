
import logging
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from typing import Any

from iris.infrastructure.settings import settings

logger = logging.getLogger(__name__)


class LongTermMemory:

    def __init__(self, db_path: str | Path | None = None):

        if db_path is None:
            database_directory = settings.DATA_DIRECTORY / "database"
            database_directory.mkdir(parents=True, exist_ok=True)
            db_path = database_directory / settings.DATABASE_NAME

        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self._initialize_database()

        logger.info("Long-Term Memory initialized: %s", self.db_path)

    def _get_connection(self):

        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row

        return connection

    def _initialize_database(self):

        with self._get_connection() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    memory_type TEXT NOT NULL DEFAULT 'general',
                    created_at TEXT NOT NULL
                )
            """)

    def add_memory(
        self,
        content: str,
        memory_type: str = "general"
    ) -> dict[str, Any]:

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Memory content cannot be empty.")

        if not isinstance(memory_type, str) or not memory_type.strip():
            raise ValueError("Memory type cannot be empty.")

        created_at = datetime.now(timezone.utc).isoformat()

        with self._get_connection() as connection:

            cursor = connection.execute(
                """
                INSERT INTO memories (content, memory_type, created_at)
                VALUES (?, ?, ?)
                """,
                (content.strip(), memory_type.strip(), created_at)
            )

            memory_id = cursor.lastrowid

        logger.info("Long-term memory saved: %s", memory_id)

        return {
            "id": memory_id,
            "content": content.strip(),
            "type": memory_type.strip(),
            "created_at": created_at
        }

    def get_memory(self, memory_id: int) -> dict[str, Any] | None:

        with self._get_connection() as connection:

            row = connection.execute(
                "SELECT * FROM memories WHERE id = ?",
                (memory_id,)
            ).fetchone()

        return self._convert_row(row) if row else None

    def get_all(self) -> list[dict[str, Any]]:

        with self._get_connection() as connection:

            rows = connection.execute(
                "SELECT * FROM memories ORDER BY id"
            ).fetchall()

        return [self._convert_row(row) for row in rows]

    def search(self, query: str) -> list[dict[str, Any]]:

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Search query cannot be empty.")

        search_query = f"%{query.strip()}%"

        with self._get_connection() as connection:

            rows = connection.execute(
                """
                SELECT * FROM memories
                WHERE content LIKE ?
                ORDER BY id
                """,
                (search_query,)
            ).fetchall()

        return [self._convert_row(row) for row in rows]

    def delete_memory(self, memory_id: int) -> bool:

        with self._get_connection() as connection:

            cursor = connection.execute(
                "DELETE FROM memories WHERE id = ?",
                (memory_id,)
            )

        deleted = cursor.rowcount > 0

        if deleted:
            logger.info("Memory deleted: %s", memory_id)

        return deleted

    def clear(self) -> None:

        with self._get_connection() as connection:
            connection.execute("DELETE FROM memories")

        logger.info("Long-term memory cleared.")

    def count(self) -> int:

        with self._get_connection() as connection:

            result = connection.execute(
                "SELECT COUNT(*) FROM memories"
            ).fetchone()

        return result[0]

    @staticmethod
    def _convert_row(row) -> dict[str, Any]:

        return {
            "id": row["id"],
            "content": row["content"],
            "type": row["memory_type"],
            "created_at": row["created_at"]
        }
