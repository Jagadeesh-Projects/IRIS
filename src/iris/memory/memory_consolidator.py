
import logging
from typing import Any

from iris.memory.memory_manager import MemoryManager

logger = logging.getLogger(__name__)


class MemoryConsolidator:

    def __init__(self, memory_manager=None):

        self.memory_manager = memory_manager or MemoryManager()

        logger.info("Memory Consolidator initialized.")

    def consolidate_memory(self, index: int) -> dict[str, Any]:

        memories = self.memory_manager.short_term.get_all()

        if not isinstance(index, int) or isinstance(index, bool):
            raise ValueError("Memory index must be an integer.")

        if index < 0 or index >= len(memories):
            raise IndexError("Memory does not exist.")

        memory = memories[index]

        saved_memory = self.memory_manager.long_term.add_memory(
            content=memory["content"],
            memory_type=memory["type"]
        )

        self.memory_manager.short_term.memories.pop(index)

        logger.info(
            "Memory consolidated into long-term storage: %s",
            saved_memory["id"]
        )

        return saved_memory

    def consolidate_all(self) -> list[dict[str, Any]]:

        memories = self.memory_manager.short_term.get_all()

        consolidated = []

        for memory in memories:

            saved_memory = self.memory_manager.long_term.add_memory(
                content=memory["content"],
                memory_type=memory["type"]
            )

            consolidated.append(saved_memory)

        self.memory_manager.short_term.clear()

        logger.info(
            "%d memories consolidated.",
            len(consolidated)
        )

        return consolidated

    def get_pending_memories(self) -> list[dict[str, Any]]:

        return self.memory_manager.short_term.get_all()

    def get_pending_count(self) -> int:

        return self.memory_manager.short_term.count()
