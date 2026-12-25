
import logging
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger(__name__)


class ShortTermMemory:

    def __init__(self, max_memories: int = 100):

        if max_memories < 1:
            raise ValueError("max_memories must be at least 1.")

        self.max_memories = max_memories
        self.memories: list[dict[str, Any]] = []

        logger.info("Short-Term Memory initialized.")

    def add_memory(
        self,
        content: str,
        memory_type: str = "general",
        metadata: dict[str, Any] | None = None
    ) -> dict[str, Any]:

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Memory content cannot be empty.")

        if not isinstance(memory_type, str) or not memory_type.strip():
            raise ValueError("Memory type cannot be empty.")

        memory = {
            "content": content.strip(),
            "type": memory_type.strip(),
            "metadata": dict(metadata) if metadata else {},
            "created_at": datetime.now(timezone.utc).isoformat()
        }

        self.memories.append(memory)

        if len(self.memories) > self.max_memories:
            self.memories.pop(0)

        logger.info("Short-term memory added.")

        return memory.copy()

    def get_all(self) -> list[dict[str, Any]]:

        return [
            {
                **memory,
                "metadata": memory["metadata"].copy()
            }
            for memory in self.memories
        ]

    def search(self, query: str) -> list[dict[str, Any]]:

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Search query cannot be empty.")

        search_terms = query.lower().split()

        results = []

        for memory in self.memories:

            content = memory["content"].lower()

            if all(term in content for term in search_terms):
                results.append({
                    **memory,
                    "metadata": memory["metadata"].copy()
                })

        return results

    def clear(self) -> None:

        self.memories.clear()

        logger.info("Short-term memory cleared.")

    def count(self) -> int:

        return len(self.memories)
