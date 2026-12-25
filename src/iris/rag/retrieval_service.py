
"""Semantic search and retrieval for IRIS RAG."""

import math

from dataclasses import dataclass, field
from typing import Any

from iris.rag.embedding_service import EmbeddingService
from iris.rag.vector_store import VectorStore


class RetrievalError(Exception):
    """Raised when semantic retrieval fails."""


@dataclass
class RetrievedChunk:
    """A retrieved chunk with its relevance score."""

    chunk_id: str
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)
    distance: float = 0.0
    similarity: float = 0.0


class RetrievalService:
    """Retrieves relevant document chunks using semantic similarity."""

    def __init__(
        self,
        embedding_service: EmbeddingService | None = None,
        vector_store: VectorStore | None = None,
    ) -> None:
        self.embedding_service = (
            embedding_service or EmbeddingService()
        )
        self.vector_store = vector_store or VectorStore()

    def search(
        self,
        query: str,
        top_k: int = 5,
        min_similarity: float | None = 0.0,
        document_id: str | None = None,
    ) -> list[RetrievedChunk]:
        """Search stored documents using a natural-language query.

        ChromaDB uses cosine distance in our configured collection.
        Similarity is calculated as 1 - cosine distance.

        Args:
            query: User's natural-language question.
            top_k: Maximum number of results to retrieve.
            min_similarity: Minimum cosine similarity to keep.
                Set to None to disable similarity filtering.
            document_id: Optional document ID filter.
        """

        self._validate_query(query)
        self._validate_top_k(top_k)
        self._validate_similarity(min_similarity)
        self._validate_document_id(document_id)

        try:
            # Convert the question into an embedding.
            query_embedding = self.embedding_service.embed_text(query)

            # Restrict search to a particular document if requested.
            where = (
                {"document_id": document_id}
                if document_id is not None
                else None
            )

            # Retrieve the nearest chunks from ChromaDB.
            search_results = self.vector_store.search(
                query_embedding=query_embedding,
                top_k=top_k,
                where=where,
            )

            retrieved_chunks = []

            for result in search_results:
                distance = float(result.distance)

                if not math.isfinite(distance):
                    raise RetrievalError(
                        "Vector database returned an invalid distance."
                    )

                similarity = 1.0 - distance

                if (
                    min_similarity is not None
                    and similarity < min_similarity
                ):
                    continue

                retrieved_chunks.append(
                    RetrievedChunk(
                        chunk_id=result.chunk_id,
                        content=result.content,
                        metadata=dict(result.metadata or {}),
                        distance=distance,
                        similarity=similarity,
                    )
                )

            return retrieved_chunks

        except RetrievalError:
            raise

        except Exception as exc:
            raise RetrievalError(
                f"Semantic retrieval failed: {exc}"
            ) from exc

    @staticmethod
    def _validate_query(query: str) -> None:
        if not isinstance(query, str):
            raise TypeError("Query must be a string.")

        if not query.strip():
            raise ValueError("Query cannot be empty.")

    @staticmethod
    def _validate_top_k(top_k: int) -> None:
        if isinstance(top_k, bool) or not isinstance(top_k, int):
            raise TypeError("top_k must be an integer.")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

    @staticmethod
    def _validate_similarity(
        min_similarity: float | None,
    ) -> None:
        if min_similarity is None:
            return

        if isinstance(min_similarity, bool) or not isinstance(
            min_similarity, (int, float)
        ):
            raise TypeError("min_similarity must be numeric or None.")

        if not math.isfinite(min_similarity):
            raise ValueError("min_similarity must be finite.")

        if not -1.0 <= min_similarity <= 1.0:
            raise ValueError(
                "min_similarity must be between -1.0 and 1.0."
            )

    @staticmethod
    def _validate_document_id(
        document_id: str | None,
    ) -> None:
        if document_id is not None:
            if not isinstance(document_id, str):
                raise TypeError("Document ID must be a string.")

            if not document_id.strip():
                raise ValueError("Document ID cannot be empty.")
