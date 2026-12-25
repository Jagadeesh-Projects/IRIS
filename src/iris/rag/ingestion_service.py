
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
class IngestionResult:
    """Summary of a successfully ingested document."""

    document_id: str
    file_name: str
    file_type: str
    chunk_count: int
    character_count: int
    word_count: int
    line_count: int
    paragraph_count: int


class DocumentIngestionService:

    def __init__(
        self,
        document_loader=None,
        text_processor=None,
        text_chunker=None,
        embedding_service=None,
        vector_store=None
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
                chunk_overlap=200
            )
        )

        self.embedding_service = (
            embedding_service or EmbeddingService()
        )

        self.vector_store = (
            vector_store or VectorStore()
        )

        logger.info("Document Ingestion Service initialized.")

    def ingest(self, file_path: str | Path) -> IngestionResult:
        """
        Load, clean, chunk, embed and store a document.

        Each ingestion receives a unique document ID so that
        separate uploads are stored independently.
        """

        if not file_path:
            raise ValueError("Document path cannot be empty.")

        try:
            path = Path(file_path).expanduser()

            if not path.exists():
                raise DocumentIngestionError(
                    f"Document does not exist: {path}"
                )

            if not path.is_file():
                raise DocumentIngestionError(
                    "The selected path is not a file."
                )

            logger.info("Starting ingestion: %s", path.name)

            # 1. Load document
            loaded = self.document_loader.load(path)

            if not loaded.content or not loaded.content.strip():
                raise DocumentIngestionError(
                    "The document contains no readable text."
                )

            # 2. Clean extracted text
            cleaned_text = self.text_processor.clean(
                loaded.content
            )

            if not cleaned_text.strip():
                raise DocumentIngestionError(
                    "Document is empty after text processing."
                )

            # 3. Calculate document statistics
            statistics = self.text_processor.get_statistics(
                cleaned_text
            )

            # 4. Generate a unique document ID
            document_id = str(uuid.uuid4())

            document_metadata = {
                "file_name": loaded.file_name,
                "file_type": loaded.file_type,
                "source_path": str(path.resolve()),
                "character_count": statistics.character_count,
                "word_count": statistics.word_count,
                "line_count": statistics.line_count,
                "paragraph_count": statistics.paragraph_count
            }

            # 5. Split text into chunks
            chunks = self.text_chunker.chunk_text(
                cleaned_text,
                metadata=document_metadata
            )

            if not chunks:
                raise DocumentIngestionError(
                    "No text chunks were generated."
                )

            # 6. Generate embeddings
            embeddings = self.embedding_service.embed_texts(
                [chunk.content for chunk in chunks]
            )

            if not embeddings or len(embeddings) != len(chunks):
                raise DocumentIngestionError(
                    "Embedding count does not match chunk count."
                )

            # 7. Store chunks and embeddings
            self.vector_store.add_chunks(
                document_id=document_id,
                chunks=chunks,
                embeddings=embeddings,
                document_metadata=document_metadata
            )

            result = IngestionResult(
                document_id=document_id,
                file_name=loaded.file_name,
                file_type=loaded.file_type,
                chunk_count=len(chunks),
                character_count=statistics.character_count,
                word_count=statistics.word_count,
                line_count=statistics.line_count,
                paragraph_count=statistics.paragraph_count
            )

            logger.info(
                "Document ingestion completed: %s | %d chunks",
                result.file_name,
                result.chunk_count
            )

            return result

        except (ValueError, DocumentIngestionError):
            raise

        except Exception as error:
            logger.exception(
                "Document ingestion failed: %s",
                file_path
            )

            raise DocumentIngestionError(
                f"Failed to ingest document: {error}"
            ) from error
