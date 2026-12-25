
import logging
from typing import Any

logger = logging.getLogger(__name__)


class ContextEngine:

    def __init__(self, max_history: int = 10):

        if max_history < 1:
            raise ValueError("max_history must be at least 1.")

        self.max_history = max_history
        self.conversation_history: list[dict[str, str]] = []

        logger.info("Context Engine initialized.")

    def add_message(self, role: str, content: str) -> None:

        if role not in ("user", "assistant"):
            raise ValueError("Role must be user or assistant.")

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Message content cannot be empty.")

        self.conversation_history.append({
            "role": role,
            "content": content.strip()
        })

        self._trim_history()

    def _trim_history(self) -> None:

        self.conversation_history = (
            self.conversation_history[-self.max_history:]
        )

    def get_history(self) -> list[dict[str, str]]:

        return [
            message.copy()
            for message in self.conversation_history
        ]

    def build_context(
        self,
        user_input: str,
        additional_context: dict[str, Any] | None = None
    ) -> dict[str, Any]:

        if not isinstance(user_input, str) or not user_input.strip():
            raise ValueError("User input cannot be empty.")

        return {
            "user_input": user_input.strip(),
            "conversation_history": self.get_history(),
            "additional_context": additional_context or {}
        }

    def clear_history(self) -> None:

        self.conversation_history.clear()

        logger.info("Conversation history cleared.")
