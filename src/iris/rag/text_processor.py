
"""Text normalization and cleaning for IRIS RAG."""

import re
import unicodedata

from dataclasses import dataclass


@dataclass
class TextStatistics:
    """Statistics about processed document text."""

    character_count: int
    word_count: int
    line_count: int
    paragraph_count: int


class TextProcessor:
    """Normalizes extracted text while preserving its structure."""

    @staticmethod
    def clean(text: str) -> str:
        """Clean extracted text without destroying its formatting."""

        if not isinstance(text, str):
            raise TypeError("Input must be a string.")

        if not text:
            return ""

        # Normalize Unicode representation.
        text = unicodedata.normalize("NFC", text)

        # Remove byte-order marks.
        text = text.replace("\ufeff", "")

        # Standardize line endings.
        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")

        # Remove unwanted control characters.
        text = "".join(
            character
            for character in text
            if character in ("\n", "\t")
            or unicodedata.category(character) != "Cc"
        )

        # Remove trailing spaces and tabs from individual lines.
        lines = [
            re.sub(r"[ \t]+$", "", line)
            for line in text.split("\n")
        ]

        text = "\n".join(lines)

        # Reduce excessive blank lines.
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()

    @staticmethod
    def get_statistics(text: str) -> TextStatistics:
        """Calculate basic statistics for processed text."""

        if not isinstance(text, str):
            raise TypeError("Input must be a string.")

        cleaned = TextProcessor.clean(text)

        if not cleaned:
            return TextStatistics(
                character_count=0,
                word_count=0,
                line_count=0,
                paragraph_count=0,
            )

        paragraphs = [
            paragraph
            for paragraph in re.split(r"\n\s*\n", cleaned)
            if paragraph.strip()
        ]

        return TextStatistics(
            character_count=len(cleaned),
            word_count=len(cleaned.split()),
            line_count=len(cleaned.splitlines()),
            paragraph_count=len(paragraphs),
        )
