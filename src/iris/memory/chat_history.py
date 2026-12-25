
import logging
import sqlite3

from pathlib import Path
from datetime import datetime, timezone
from typing import Any

from iris.infrastructure.settings import settings

logger = logging.getLogger(__name__)


class ChatHistory:

    def __init__(self, db_path: str | Path | None = None):

        if db_path is None:

            database_directory = (
                settings.DATA_DIRECTORY / "database"
            )

            database_directory.mkdir(
                parents=True,
                exist_ok=True
            )

            db_path = (
                database_directory / settings.DATABASE_NAME
            )

        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self._initialize_database()

        logger.info(
            "Chat History initialized: %s",
            self.db_path
        )

    def _get_connection(self):

        connection = sqlite3.connect(self.db_path)

        connection.row_factory = sqlite3.Row

        connection.execute("PRAGMA foreign_keys = ON")

        return connection

    @staticmethod
    def _get_timestamp():

        return datetime.now(timezone.utc).isoformat()

    def _initialize_database(self):

        with self._get_connection() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS conversations (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    title TEXT NOT NULL DEFAULT 'New Chat',

                    created_at TEXT NOT NULL,

                    updated_at TEXT NOT NULL

                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS chat_messages (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    conversation_id INTEGER NOT NULL,

                    role TEXT NOT NULL,

                    content TEXT NOT NULL,

                    created_at TEXT NOT NULL,

                    FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE

                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_chat_messages_conversation

                ON chat_messages(conversation_id)
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_chat_messages_created

                ON chat_messages(created_at)
            """)

    def create_conversation(
        self,
        title: str = "New Chat"
    ) -> dict[str, Any]:

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Conversation title cannot be empty.")

        timestamp = self._get_timestamp()

        with self._get_connection() as connection:

            cursor = connection.execute(
                """
                INSERT INTO conversations (
                    title,
                    created_at,
                    updated_at
                )
                VALUES (?, ?, ?)
                """,
                (
                    title.strip(),
                    timestamp,
                    timestamp
                )
            )

            conversation_id = cursor.lastrowid

        logger.info(
            "Conversation created: %s",
            conversation_id
        )

        return self.get_conversation(conversation_id)

    def get_conversation(
        self,
        conversation_id: int
    ) -> dict[str, Any] | None:

        with self._get_connection() as connection:

            row = connection.execute(
                """
                SELECT
                    c.*,
                    COUNT(m.id) AS message_count

                FROM conversations c

                LEFT JOIN chat_messages m
                    ON c.id = m.conversation_id

                WHERE c.id = ?

                GROUP BY c.id
                """,
                (conversation_id,)
            ).fetchone()

        return dict(row) if row else None

    def get_all_conversations(self) -> list[dict[str, Any]]:

        with self._get_connection() as connection:

            rows = connection.execute(
                """
                SELECT
                    c.id,
                    c.title,
                    c.created_at,
                    c.updated_at,
                    COUNT(m.id) AS message_count,

                    (
                        SELECT content
                        FROM chat_messages
                        WHERE conversation_id = c.id
                        ORDER BY id DESC
                        LIMIT 1
                    ) AS last_message

                FROM conversations c

                LEFT JOIN chat_messages m
                    ON c.id = m.conversation_id

                GROUP BY c.id

                ORDER BY c.updated_at DESC, c.id DESC
                """
            ).fetchall()

        return [dict(row) for row in rows]

    def add_message(
        self,
        conversation_id: int,
        role: str,
        content: str
    ) -> dict[str, Any]:

        if not isinstance(role, str) or not role.strip():
            raise ValueError("Message role cannot be empty.")

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Message content cannot be empty.")

        timestamp = self._get_timestamp()

        with self._get_connection() as connection:

            conversation = connection.execute(
                """
                SELECT id
                FROM conversations
                WHERE id = ?
                """,
                (conversation_id,)
            ).fetchone()

            if conversation is None:
                raise ValueError("Conversation does not exist.")

            cursor = connection.execute(
                """
                INSERT INTO chat_messages (
                    conversation_id,
                    role,
                    content,
                    created_at
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    conversation_id,
                    role.strip(),
                    content.strip(),
                    timestamp
                )
            )

            message_id = cursor.lastrowid

            connection.execute(
                """
                UPDATE conversations
                SET updated_at = ?
                WHERE id = ?
                """,
                (timestamp, conversation_id)
            )

        logger.info(
            "Message saved: conversation=%s message=%s",
            conversation_id,
            message_id
        )

        return {
            "id": message_id,
            "conversation_id": conversation_id,
            "role": role.strip(),
            "content": content.strip(),
            "created_at": timestamp
        }

    def get_messages(
        self,
        conversation_id: int
    ) -> list[dict[str, Any]]:

        with self._get_connection() as connection:

            rows = connection.execute(
                """
                SELECT *
                FROM chat_messages
                WHERE conversation_id = ?
                ORDER BY id ASC
                """,
                (conversation_id,)
            ).fetchall()

        return [dict(row) for row in rows]

    def rename_conversation(
        self,
        conversation_id: int,
        new_title: str
    ) -> bool:

        if not isinstance(new_title, str) or not new_title.strip():
            raise ValueError("Conversation title cannot be empty.")

        with self._get_connection() as connection:

            cursor = connection.execute(
                """
                UPDATE conversations

                SET title = ?, updated_at = ?

                WHERE id = ?
                """,
                (
                    new_title.strip(),
                    self._get_timestamp(),
                    conversation_id
                )
            )

        return cursor.rowcount > 0

    def delete_conversation(
        self,
        conversation_id: int
    ) -> bool:

        with self._get_connection() as connection:

            cursor = connection.execute(
                """
                DELETE FROM conversations
                WHERE id = ?
                """,
                (conversation_id,)
            )

        deleted = cursor.rowcount > 0

        if deleted:

            logger.info(
                "Conversation deleted: %s",
                conversation_id
            )

        return deleted

    def search_chats(
        self,
        query: str
    ) -> list[dict[str, Any]]:

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Search query cannot be empty.")

        escaped_query = (
            query.strip()
            .replace("\\", "\\\\")
            .replace("%", "\\%")
            .replace("_", "\\_")
        )

        search_pattern = f"%{escaped_query}%"

        with self._get_connection() as connection:

            rows = connection.execute(
                """
                SELECT
                    c.id AS conversation_id,
                    c.title,
                    c.updated_at,
                    m.id AS message_id,
                    m.role,
                    m.content,
                    m.created_at

                FROM chat_messages m

                INNER JOIN conversations c
                    ON c.id = m.conversation_id

                WHERE m.content LIKE ? ESCAPE '\\'

                ORDER BY m.created_at DESC
                """,
                (search_pattern,)
            ).fetchall()

        return [dict(row) for row in rows]

    def clear_all(self) -> None:

        with self._get_connection() as connection:

            connection.execute(
                "DELETE FROM conversations"
            )

        logger.info("All chat history cleared.")

    def conversation_count(self) -> int:

        with self._get_connection() as connection:

            result = connection.execute(
                "SELECT COUNT(*) FROM conversations"
            ).fetchone()

        return result[0]
