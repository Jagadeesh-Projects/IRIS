
"""Persistent vector storage for IRIS document intelligence."""

import json
import math

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import chromadb

from iris.infrastructure.settings import settings
from iris.rag.text_chunker import TextChunk


class VectorStoreError(Exception):
    """Raised when vector storage operations fail."""


@dataclass
class StoredChunk:
    """A document chunk retrieved from vector storage."""

    chunk_id: str
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class VectorSearchResult:
    """A semantically retrieved document chunk."""

    chunk_id: str
    content: str
    metadata: dict[str, Any]
    distance: float


class VectorStore:
    """Manages persistent document embeddings using ChromaDB."""

    def __init__(
        self,
        persist_directory: str | Path | None = None,
        collection_name: str = "iris_documents",
        client: Any = None,
    ) -> None:
        if not isinstance(collection_name, str) or not collection_name.strip():
            raise ValueError("Collection name cannot be empty.")

        if client is not None and persist_directory is not None:
            raise ValueError(
                "Provide either a custom client or a persistence directory."
            )

        self.persist_directory = Path(
            persist_directory
            if persist_directory is not None
            else settings.DATA_DIRECTORY / "vector_store"
        ).expanduser()

        self.collection_name = collection_name.strip()

        try:
            if client is not None:
                self.client = client
            else:
                self.persist_directory.mkdir(
                    parents=True,
                    exist_ok=True,
                )
                self.client = chromadb.PersistentClient(
                    path=str(self.persist_directory.resolve())
                )

            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"},
            )

        except Exception as exc:
            raise VectorStoreError(
                f"Could not initialize vector database: {exc}"
            ) from exc

    def add_chunks(
        self,
        document_id: str,
        chunks: list[TextChunk],
        embeddings: list[list[float]],
        document_metadata: dict[str, Any] | None = None,
    ) -> int:
        """Store chunks and their corresponding embeddings."""

        if not isinstance(document_id, str) or not document_id.strip():
            raise ValueError("Document ID cannot be empty.")

        if not isinstance(chunks, (list, tuple)):
            raise TypeError("Chunks must be a list or tuple.")

        if not isinstance(embeddings, (list, tuple)):
            raise TypeError("Embeddings must be a list or tuple.")

        if not chunks:
            if embeddings:
                raise ValueError(
                    "Embeddings were supplied without document chunks."
                )
            return 0

        if len(chunks) != len(embeddings):
            raise ValueError(
                "The number of chunks and embeddings must match."
            )

        if document_metadata is not None and not isinstance(
            document_metadata, dict
        ):
            raise TypeError("Document metadata must be a dictionary.")

        ids = []
        documents = []
        metadatas = []
        vectors = []
        dimensions = set()

        for index, (chunk, embedding) in enumerate(
            zip(chunks, embeddings)
        ):
            if not isinstance(chunk, TextChunk):
                raise TypeError("Every item must be a TextChunk.")

            if not isinstance(chunk.content, str) or not chunk.content.strip():
                raise ValueError("Chunk content cannot be empty.")

            vector = self._validate_vector(embedding)
            dimensions.add(len(vector))

            chunk_id = f"{document_id}:{chunk.chunk_index}"

            metadata = self._sanitize_metadata(
                document_metadata or {}
            )
            metadata.update(
                self._sanitize_metadata(chunk.metadata)
            )

            # Reserved metadata is controlled by this storage layer.
            metadata.update({
                "document_id": document_id,
                "chunk_index": int(chunk.chunk_index),
                "start_char": int(chunk.start_char),
                "end_char": int(chunk.end_char),
            })

            ids.append(chunk_id)
            documents.append(chunk.content)
            metadatas.append(metadata)
            vectors.append(vector)

        if len(dimensions) != 1:
            raise ValueError(
                "All embeddings must have the same dimensions."
            )

        try:
            self.collection.upsert(
                ids=ids,
                embeddings=vectors,
                documents=documents,
                metadatas=metadatas,
            )
            return len(ids)

        except Exception as exc:
            raise VectorStoreError(
                f"Could not store document chunks: {exc}"
            ) from exc

    def search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
        where: dict[str, Any] | None = None,
    ) -> list[VectorSearchResult]:
        """Retrieve the most similar chunks for a query vector."""

        if isinstance(top_k, bool) or not isinstance(top_k, int):
            raise TypeError("top_k must be an integer.")

        if top_k <= 0:
            raise ValueError("top_k must be positive.")

        if where is not None and not isinstance(where, dict):
            raise TypeError("Search filter must be a dictionary.")

        vector = self._validate_vector(query_embedding)

        try:
            response = self.collection.query(
                query_embeddings=[vector],
                n_results=top_k,
                where=where,
                include=[
                    "documents",
                    "metadatas",
                    "distances",
                ],
            )

            ids = response["ids"][0]
            documents = response["documents"][0]
            metadatas = response["metadatas"][0]
            distances = response["distances"][0]

            results = []

            for chunk_id, content, metadata, distance in zip(
                ids,
                documents,
                metadatas,
                distances,
            ):
                results.append(
                    VectorSearchResult(
                        chunk_id=chunk_id,
                        content=content,
                        metadata=metadata or {},
                        distance=float(distance),
                    )
                )

            return results

        except Exception as exc:
            raise VectorStoreError(
                f"Vector search failed: {exc}"
            ) from exc

    def get_document_chunks(
        self,
        document_id: str,
    ) -> list[StoredChunk]:
        """Retrieve every stored chunk belonging to a document."""

        if not isinstance(document_id, str) or not document_id.strip():
            raise ValueError("Document ID cannot be empty.")

        try:
            response = self.collection.get(
                where={"document_id": document_id},
                include=["documents", "metadatas"],
            )

            results = [
                StoredChunk(
                    chunk_id=chunk_id,
                    content=content,
                    metadata=metadata or {},
                )
                for chunk_id, content, metadata in zip(
                    response["ids"],
                    response["documents"],
                    response["metadatas"],
                )
            ]

            return sorted(
                results,
                key=lambda item: item.metadata.get("chunk_index", 0),
            )

        except Exception as exc:
            raise VectorStoreError(
                f"Could not retrieve document chunks: {exc}"
            ) from exc

    def delete_document(self, document_id: str) -> int:
        """Delete all chunks associated with a document."""

        if not isinstance(document_id, str) or not document_id.strip():
            raise ValueError("Document ID cannot be empty.")

        try:
            existing = self.collection.get(
                where={"document_id": document_id},
                include=[],
            )

            count = len(existing["ids"])

            if count:
                self.collection.delete(
                    where={"document_id": document_id}
                )

            return count

        except Exception as exc:
            raise VectorStoreError(
                f"Could not delete document: {exc}"
            ) from exc

    def count(self) -> int:
        """Return the total number of stored chunks."""

        try:
            return self.collection.count()
        except Exception as exc:
            raise VectorStoreError(
                f"Could not count stored chunks: {exc}"
            ) from exc

    @staticmethod
    def _validate_vector(vector: Any) -> list[float]:
        """Validate an embedding before storage or search."""

        if not isinstance(vector, (list, tuple)) or not vector:
            raise ValueError("Embedding vector cannot be empty.")

        values = []

        for value in vector:
            if isinstance(value, bool) or not isinstance(
                value, (int, float)
            ):
                raise ValueError("Embedding values must be numeric.")

            number = float(value)

            if not math.isfinite(number):
                raise ValueError(
                    "Embedding contains an invalid numeric value."
                )

            values.append(number)

        return values

    @staticmethod
    def _sanitize_metadata(
        metadata: dict[str, Any],
    ) -> dict[str, Any]:
        """Convert metadata into ChromaDB-compatible scalar values."""

        result = {}

        for key, value in metadata.items():
            if not isinstance(key, str) or not key:
                continue

            if value is None:
                continue

            if isinstance(value, (str, int, float, bool)):
                result[key] = value

            elif isinstance(value, Path):
                result[key] = str(value)

            else:
                result[key] = json.dumps(
                    value,
                    ensure_ascii=False,
                    default=str,
                )

        return result
