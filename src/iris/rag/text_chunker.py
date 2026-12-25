
"""Intelligent text chunking for IRIS RAG."""

from dataclasses import dataclass, field
from typing import Any

from iris.rag.text_processor import TextProcessor


@dataclass
class TextChunk:
    """Represents an individual document chunk."""

    content: str
    chunk_index: int
    start_char: int
    end_char: int
    metadata: dict[str, Any] = field(default_factory=dict)


class TextChunker:
    """Splits document text into overlapping, meaningful chunks."""

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
    ) -> None:
        if chunk_size <= 0:
            raise ValueError("Chunk size must be positive.")

        if chunk_overlap < 0:
            raise ValueError("Chunk overlap cannot be negative.")

        if chunk_overlap >= chunk_size:
            raise ValueError(
                "Chunk overlap must be smaller than chunk size."
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_text(
        self,
        text: str,
        metadata: dict[str, Any] | None = None,
    ) -> list[TextChunk]:
        """Split text while preserving useful text boundaries.

        Character offsets refer to the cleaned text.
        """

        if not isinstance(text, str):
            raise TypeError("Input must be a string.")

        cleaned_text = TextProcessor.clean(text)

        if not cleaned_text:
            return []

        source_metadata = dict(metadata or {})
        chunks: list[TextChunk] = []

        start = 0
        text_length = len(cleaned_text)

        while start < text_length:
            max_end = min(
                start + self.chunk_size,
                text_length,
            )

            end = self._find_boundary(
                cleaned_text,
                start,
                max_end,
            )

            # Remove surrounding whitespace while keeping
            # character offsets accurate.
            actual_start = start
            actual_end = end

            while (
                actual_start < actual_end
                and cleaned_text[actual_start].isspace()
            ):
                actual_start += 1

            while (
                actual_end > actual_start
                and cleaned_text[actual_end - 1].isspace()
            ):
                actual_end -= 1

            content = cleaned_text[actual_start:actual_end]

            if content:
                chunk_metadata = dict(source_metadata)
                chunk_metadata["chunk_index"] = len(chunks)

                chunks.append(
                    TextChunk(
                        content=content,
                        chunk_index=len(chunks),
                        start_char=actual_start,
                        end_char=actual_end,
                        metadata=chunk_metadata,
                    )
                )

            if end >= text_length:
                break

            next_start = max(
                start + 1,
                end - self.chunk_overlap,
            )

            # Prefer starting the next chunk at a word boundary.
            if next_start < text_length:
                while (
                    next_start < text_length
                    and not cleaned_text[next_start].isspace()
                ):
                    next_start += 1

                while (
                    next_start < text_length
                    and cleaned_text[next_start].isspace()
                ):
                    next_start += 1

            # Safety against an infinite loop.
            if next_start <= start:
                next_start = end

            start = next_start

        return chunks

    @staticmethod
    def _find_boundary(
        text: str,
        start: int,
        max_end: int,
    ) -> int:
        """Find a suitable paragraph, sentence, or word boundary."""

        if max_end == len(text):
            return max_end

        minimum_boundary = start + int(
            (max_end - start) * 0.6
        )

        candidates = [
            (text.rfind("\n\n", minimum_boundary, max_end), 2),
            (text.rfind("\n", minimum_boundary, max_end), 1),
            (text.rfind(". ", minimum_boundary, max_end), 2),
            (text.rfind("? ", minimum_boundary, max_end), 2),
            (text.rfind("! ", minimum_boundary, max_end), 2),
            (text.rfind(" ", minimum_boundary, max_end), 1),
        ]

        valid_candidates = [
            position + separator_length
            for position, separator_length in candidates
            if position >= minimum_boundary
        ]

        if valid_candidates:
            return max(valid_candidates)

        # If no useful boundary exists, split at the size limit.
        return max_end
