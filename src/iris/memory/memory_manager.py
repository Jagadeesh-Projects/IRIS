
import logging
from typing import Any

from iris.memory.short_term import ShortTermMemory
from iris.memory.long_term import LongTermMemory

logger = logging.getLogger(__name__)


class MemoryManager:

    def __init__(
        self,
        short_term=None,
        long_term=None
    ):

        self.short_term = short_term or ShortTermMemory()
        self.long_term = long_term or LongTermMemory()

        logger.info("Memory Manager initialized.")

    def remember(
        self,
        content: str,
        memory_type: str = "general",
        permanent: bool = False,
        metadata: dict[str, Any] | None = None
    ) -> dict[str, Any]:

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Memory content cannot be empty.")

        if permanent:

            memory = self.long_term.add_memory(
                content=content,
                memory_type=memory_type
            )

            storage = "long_term"

        else:

            memory = self.short_term.add_memory(
                content=content,
                memory_type=memory_type,
                metadata=metadata
            )

            storage = "short_term"

        logger.info("Memory stored in %s.", storage)

        return {
            "storage": storage,
            "memory": memory
        }

    def recall(
        self,
        query: str,
        include_short_term: bool = True,
        include_long_term: bool = True
    ) -> dict[str, list[dict[str, Any]]]:

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Search query cannot be empty.")

        results = {
            "short_term": [],
            "long_term": []
        }

        if include_short_term:
            results["short_term"] = self.short_term.search(query)

        if include_long_term:
            results["long_term"] = self.long_term.search(query)

        return results

    def get_all_memories(self) -> dict[str, list[dict[str, Any]]]:

        return {
            "short_term": self.short_term.get_all(),
            "long_term": self.long_term.get_all()
        }

    def forget(
        self,
        memory_id: int,
        permanent: bool = False
    ) -> bool:

        if permanent:
            return self.long_term.delete_memory(memory_id)

        if memory_id < 0:
            raise ValueError("Invalid memory ID.")

        memories = self.short_term.get_all()

        if memory_id >= len(memories):
            return False

        self.short_term.memories.pop(memory_id)

        return True

    def clear_short_term(self) -> None:

        self.short_term.clear()

        logger.info("Short-term memory cleared.")

    def clear_long_term(self) -> None:

        self.long_term.clear()

        logger.info("Long-term memory cleared.")
