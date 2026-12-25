
import logging
import re
from typing import Any

from iris.memory.memory_manager import MemoryManager

logger = logging.getLogger(__name__)


class MemoryRetriever:

    def __init__(self, memory_manager=None):

        self.memory_manager = memory_manager or MemoryManager()

        logger.info("Memory Retriever initialized.")

    @staticmethod
    def _tokenize(text: str) -> set[str]:

        return set(re.findall(r"\b\w+\b", text.lower()))

    def retrieve(
        self,
        query: str,
        limit: int = 5
    ) -> list[dict[str, Any]]:

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Search query cannot be empty.")

        if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
            raise ValueError("Limit must be a positive integer.")

        results = self.memory_manager.recall(query.strip())

        query_words = self._tokenize(query)

        ranked_memories = []

        for storage, memories in results.items():

            for memory in memories:

                memory_words = self._tokenize(memory["content"])

                matched_words = query_words.intersection(memory_words)

                if not matched_words:
                    continue

                score = len(matched_words) / len(query_words)

                ranked_memories.append({
                    **memory,
                    "storage": storage,
                    "relevance_score": round(score, 3)
                })

        ranked_memories.sort(
            key=lambda item: item["relevance_score"],
            reverse=True
        )

        logger.info(
            "Retrieved %d relevant memories.",
            min(len(ranked_memories), limit)
        )

        return ranked_memories[:limit]

    def build_memory_context(
        self,
        query: str,
        limit: int = 5
    ) -> str:

        memories = self.retrieve(query, limit)

        if not memories:
            return ""

        context_lines = [
            "Relevant information from previous conversations:"
        ]

        for memory in memories:
            context_lines.append(
                f"- {memory['content']}"
            )

        return "\n".join(context_lines)

    def clear(self) -> None:

        self.memory_manager.clear_short_term()
        logger.info("Short-term retrieval context cleared.")
