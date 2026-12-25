
"""Local embedding generation for IRIS using Ollama."""

import math
from typing import Any

import ollama


class EmbeddingError(Exception):
    """Raised when embedding generation fails."""


class EmbeddingService:
    """Generates text embeddings using a local Ollama model."""

    def __init__(
        self,
        model: str = "nomic-embed-text",
        host: str = "http://localhost:11434",
        client: Any = None,
    ) -> None:
        if not isinstance(model, str) or not model.strip():
            raise ValueError("Embedding model name cannot be empty.")

        if not isinstance(host, str) or not host.strip():
            raise ValueError("Ollama host cannot be empty.")

        self.model = model.strip()
        self.host = host.strip()

        self.client = (
            client
            if client is not None
            else ollama.Client(host=self.host)
        )

    def embed_text(self, text: str) -> list[float]:
        """Generate an embedding for a single text."""

        return self.embed_texts([text])[0]

    def embed_texts(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """Generate embeddings for multiple texts."""

        if not isinstance(texts, (list, tuple)):
            raise TypeError("Texts must be a list or tuple of strings.")

        if not texts:
            return []

        for text in texts:
            self._validate_text(text)

        try:
            response = self.client.embed(
                model=self.model,
                input=list(texts),
            )

            embeddings = self._extract_embeddings(response)

            if len(embeddings) != len(texts):
                raise EmbeddingError(
                    "The number of returned embeddings "
                    "does not match the number of input texts."
                )

            vectors = [
                self._validate_vector(vector)
                for vector in embeddings
            ]

            dimensions = {len(vector) for vector in vectors}

            if len(dimensions) != 1:
                raise EmbeddingError(
                    "Embedding dimensions are inconsistent."
                )

            return vectors

        except EmbeddingError:
            raise

        except Exception as exc:
            raise EmbeddingError(
                f"Failed to generate embeddings: {exc}"
            ) from exc

    @staticmethod
    def _validate_text(text: str) -> None:
        """Validate individual input text."""

        if not isinstance(text, str):
            raise TypeError("Each input must be a string.")

        if not text.strip():
            raise ValueError("Input text cannot be empty.")

    @staticmethod
    def _extract_embeddings(response: Any) -> list:
        """Extract embeddings from an Ollama response."""

        if isinstance(response, dict):
            embeddings = response.get("embeddings")
        else:
            embeddings = getattr(response, "embeddings", None)

        if not isinstance(embeddings, (list, tuple)):
            raise EmbeddingError(
                "Invalid Ollama response: embeddings not found."
            )

        return list(embeddings)

    @staticmethod
    def _validate_vector(vector: Any) -> list[float]:
        """Validate and normalize an embedding vector."""

        if not isinstance(vector, (list, tuple)) or not vector:
            raise EmbeddingError(
                "Embedding vector is empty or invalid."
            )

        result = []

        for value in vector:
            if isinstance(value, bool) or not isinstance(
                value, (int, float)
            ):
                raise EmbeddingError(
                    "Embedding contains a non-numeric value."
                )

            number = float(value)

            if not math.isfinite(number):
                raise EmbeddingError(
                    "Embedding contains an invalid numeric value."
                )

            result.append(number)

        return result
