
import logging
import uuid

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from iris.rag.document_loader import DocumentLoader
from iris.rag.text_processor import TextProcessor
from iris.rag.text_chunker import TextChunker
from iris.rag.embedding_service import EmbeddingService
from iris.rag.vector_store import VectorStore


logger = logging.getLogger(__name__)


class DocumentIngestionError(Exception):
    """Raised when document ingestion fails."""


@dataclass
class DocumentIngestionResult:
    document_id: str
    file_name: str
    file_type: str
    chunk_count: int
    character_count: int
    word_count: int


class DocumentIngestionService:
    """
    Coordinates document loading, cleaning, chunking,
    embedding generation, and vector storage.
    """

    def __init__(
        self,
        document_loader=None,
        text_processor=None,
        text_chunker=None,
        embedding_service=None,
        vector_store=None,
    ):
        self.document_loader = (
            document_loader or DocumentLoader()
        )

        self.text_processor = (
            text_processor or TextProcessor()
        )

        self.text_chunker = (
            text_chunker or TextChunker(
                chunk_size=1000,
                chunk_overlap=200,
            )
        )

        self.embedding_service = (
            embedding_service or EmbeddingService()
        )

        self.vector_store = (
            vector_store or VectorStore()
        )

        logger.info("Document Ingestion Service initialized.")

    def ingest(self, file_path: str | Path) -> DocumentIngestionResult:
        """
        Ingest a document into the vector database.

        Pipeline:
            Load -> Clean -> Chunk -> Embed -> Store
        """

        path = Path(file_path)

        if not path.exists():
            raise DocumentIngestionError(
                f"Document does not exist: {path}"
            )

        if not path.is_file():
            raise DocumentIngestionError(
                "The selected path is not a file."
            )

        try:
            # 1. Load document
            loaded_document = self.document_loader.load(path)

            # 2. Clean extracted content
            cleaned_text = self.text_processor.clean(
                loaded_document.content
            )

            if not cleaned_text.strip():
                raise DocumentIngestionError(
                    "The document contains no readable text."
                )

            # 3. Calculate document statistics
            statistics = self.text_processor.get_statistics(
                cleaned_text
            )

            # 4. Generate a unique document ID
            document_id = str(uuid.uuid4())

            document_metadata: dict[str, Any] = {
                "document_id": document_id,
                "file_name": loaded_document.file_name,
                "file_type": loaded_document.file_type,
                "source_path": str(loaded_document.source_path),
                "character_count": statistics.character_count,
                "word_count": statistics.word_count,
                "line_count": statistics.line_count,
                "paragraph_count": statistics.paragraph_count,
            }

            # 5. Split document into chunks
            chunks = self.text_chunker.chunk_text(
                cleaned_text,
                metadata=document_metadata,
            )

            if not chunks:
                raise DocumentIngestionError(
                    "No text chunks could be generated."
                )

            # 6. Generate embeddings
            texts = [
                chunk.content
                for chunk in chunks
            ]

            embeddings = self.embedding_service.embed_texts(
                texts
            )

            if len(embeddings) != len(chunks):
                raise DocumentIngestionError(
                    "Embedding count does not match chunk count."
                )

            # 7. Store chunks and embeddings
            stored_count = self.vector_store.add_chunks(
                document_id=document_id,
                chunks=chunks,
                embeddings=embeddings,
                document_metadata=document_metadata,
            )

            if stored_count != len(chunks):
                raise DocumentIngestionError(
                    "Not all document chunks were stored."
                )

            logger.info(
                "Document ingested successfully: %s (%s chunks)",
                loaded_document.file_name,
                stored_count,
            )

            return DocumentIngestionResult(
                document_id=document_id,
                file_name=loaded_document.file_name,
                file_type=loaded_document.file_type,
                chunk_count=stored_count,
                character_count=statistics.character_count,
                word_count=statistics.word_count,
            )

        except DocumentIngestionError:
            raise

        except Exception as error:
            logger.exception(
                "Document ingestion failed: %s",
                path,
            )

            raise DocumentIngestionError(
                f"Unable to ingest document: {error}"
            ) from error
