
import logging
import re

from iris.agents.base_agent import BaseAgent
from iris.memory.memory_manager import MemoryManager
from iris.memory.memory_retriever import MemoryRetriever

logger = logging.getLogger(__name__)


class MemoryAgent(BaseAgent):

    def __init__(self, memory_manager=None, memory_retriever=None):

        super().__init__(
            name="Memory Agent",
            description="Stores, retrieves and manages user memories."
        )

        self.memory_manager = memory_manager or MemoryManager()

        self.memory_retriever = (
            memory_retriever or MemoryRetriever(self.memory_manager)
        )

        logger.info("Memory Agent initialized.")

    @staticmethod
    def _extract_query(user_input: str) -> str:

        text = user_input.lower().strip()

        empty_queries = {
            "what do you know",
            "what do you remember",
            "do you remember",
            "recall",
            "find",
            "search for",
            "tell me about"
        }

        text = re.sub(r"[?.!,]+$", "", text).strip()

        if text in empty_queries:
            return ""

        prefixes = [
            "what do you remember about",
            "what do you know about",
            "tell me about",
            "do you remember",
            "what is my",
            "what's my",
            "recall",
            "search for",
            "find"
        ]

        for prefix in prefixes:
            if text.startswith(prefix):
                text = text[len(prefix):].strip()
                break

        return text.rstrip("?.!, ").strip()

    def execute(self, user_input: str, context=None) -> str:

        if not isinstance(user_input, str) or not user_input.strip():
            raise ValueError("User input cannot be empty.")

        text = user_input.strip()
        normalized = text.lower()

        try:

            # STORE MEMORY
            if normalized.startswith(("remember", "save this")):

                content = re.sub(
                    r"^(remember|save this)(\s+that)?\s*",
                    "",
                    text,
                    count=1,
                    flags=re.IGNORECASE
                ).strip()

                if not content:
                    return "What would you like me to remember?"

                result = self.memory_manager.remember(
                    content=content,
                    memory_type="general",
                    permanent=True
                )

                return (
                    f"I've saved this in long-term memory: "
                    f"{result['memory']['content']}"
                )

            # RECALL MEMORY
            recall_prefixes = (
                "what do you remember",
                "what do you know",
                "tell me about",
                "do you remember",
                "what is my",
                "what's my",
                "recall",
                "search for",
                "find"
            )

            if normalized.startswith(recall_prefixes):

                query = self._extract_query(text)

                if not query:
                    return "What information would you like me to recall?"

                memories = self.memory_retriever.retrieve(
                    query,
                    limit=5
                )

                if not memories:
                    return f"I couldn't find any memories about '{query}'."

                response = ["Here is what I remember:"]

                for memory in memories:
                    response.append(f"- {memory['content']}")

                return "\n".join(response)

            # FORGET MEMORY
            if normalized.startswith("forget"):

                query = normalized[len("forget"):].strip()
                query = re.sub(r"^(about|that)\s+", "", query)
                query = query.rstrip("?.! ")

                if not query:
                    return "What information would you like me to forget?"

                memories = self.memory_manager.recall(query)

                deleted_count = 0

                for memory in memories["long_term"]:
                    if self.memory_manager.long_term.delete_memory(
                        memory["id"]
                    ):
                        deleted_count += 1

                if deleted_count == 0:
                    return (
                        f"I couldn't find any permanent memories "
                        f"about '{query}'."
                    )

                return (
                    f"I've deleted {deleted_count} matching "
                    f"permanent memory record(s)."
                )

            return (
                "I can help you remember, recall, or forget information. "
                "What would you like me to do?"
            )

        except Exception:
            logger.exception("Memory Agent failed.")
            raise
