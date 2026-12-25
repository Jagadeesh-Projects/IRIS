
import logging
from typing import Any

from iris.agents.base_agent import BaseAgent
from iris.models.llm_service import LLMService
from iris.rag.rag_answer_generator import RAGAnswerGenerator

logger = logging.getLogger(__name__)


class ResearchAgent(BaseAgent):

    def __init__(
        self,
        llm_service=None,
        rag_answer_generator=None
    ):
        super().__init__(
            name="Research Agent",
            description=(
                "Researches topics, answers questions using uploaded "
                "documents, and produces structured explanations."
            )
        )

        self.llm_service = llm_service or LLMService()
        self.rag_answer_generator = rag_answer_generator

        logger.info("Research Agent initialized.")

    def _get_rag_generator(self):
        if self.rag_answer_generator is None:
            self.rag_answer_generator = RAGAnswerGenerator()

        return self.rag_answer_generator

    @staticmethod
    def _format_sources(sources: list) -> str:
        if not sources:
            return ""

        lines = ["", "### Document Sources"]

        for index, source in enumerate(sources, start=1):
            source_id = getattr(source, "source_id", None) or f"S{index}"
            file_name = (
                getattr(source, "file_name", None)
                or "Unknown document"
            )
            chunk_index = getattr(source, "chunk_index", None)
            similarity = getattr(source, "similarity", None)

            details = [f"[{source_id}] {file_name}"]

            if chunk_index is not None:
                details.append(f"Chunk: {chunk_index}")

            if isinstance(similarity, (int, float)):
                details.append(f"Similarity: {similarity:.3f}")

            lines.append("- " + " | ".join(details))

        return "\n".join(lines)

    def _try_rag(
        self,
        user_input: str,
        context: dict[str, Any]
    ):
        # RAG is opt-in. Normal research requests use the LLM directly.
        if not context.get("use_rag", False):
            return None

        top_k = context.get("top_k", 5)
        min_similarity = context.get("min_similarity", 0.0)
        document_id = context.get("document_id")

        try:
            generator = self._get_rag_generator()

            result = generator.generate_answer(
                question=user_input,
                top_k=top_k,
                min_similarity=min_similarity,
                document_id=document_id
            )

            if not isinstance(result.answer, str):
                raise RuntimeError(
                    "RAG generator returned an invalid answer."
                )

            if result.retrieved_chunks_count > 0:
                sources_text = self._format_sources(result.sources)

                logger.info(
                    "RAG research completed using %d document chunks.",
                    result.retrieved_chunks_count
                )

                return result.answer.strip() + sources_text

            logger.info(
                "No relevant document chunks found. "
                "Using general research fallback."
            )

            return None

        except Exception:
            logger.exception(
                "RAG retrieval failed. Using general research fallback."
            )
            return None

    def _general_research(
        self,
        user_input: str,
        context: dict[str, Any],
        fallback_reason: str
    ) -> str:

        research_prompt = f"""
You are IRIS Research Agent.

Your task is to provide a clear, accurate and well-structured
research response.

Follow these instructions:
1. Understand the research topic.
2. Explain the important concepts.
3. Organize information using headings and bullet points.
4. Include examples wherever useful.
5. Mention uncertainty when information is unclear.
6. Never invent sources, citations or statistics.
7. If the question requires current information, clearly state
   that live web research has not been performed.
8. Do not claim that an answer is based on uploaded documents
   unless document content was actually retrieved.

Document retrieval status:
{fallback_reason}

Additional context:
{context or "No additional context provided."}

Research topic:
{user_input.strip()}
"""

        response = self.llm_service.chat(research_prompt)

        if not isinstance(response, str) or not response.strip():
            raise RuntimeError(
                "Research Agent received an empty response."
            )

        return response.strip()

    def execute(
        self,
        user_input: str,
        context: dict[str, Any] | None = None
    ) -> str:

        if not isinstance(user_input, str) or not user_input.strip():
            raise ValueError("Research query cannot be empty.")

        context_data = context if isinstance(context, dict) else {}

        try:
            logger.info("Researching topic: %s", user_input)

            rag_response = self._try_rag(
                user_input.strip(),
                context_data
            )

            if rag_response:
                return rag_response

            if not context_data.get("use_rag", False):
                fallback_reason = (
                    "Document retrieval was disabled for this request. "
                    "The response will use general model knowledge."
                )
            else:
                fallback_reason = (
                    "No relevant uploaded-document content was retrieved. "
                    "The response will use general model knowledge and "
                    "is not grounded in uploaded documents."
                )

            return self._general_research(
                user_input=user_input,
                context=context_data,
                fallback_reason=fallback_reason
            )

        except Exception:
            logger.exception("Research Agent failed.")
            raise
