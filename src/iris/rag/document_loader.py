
"""Document loading and text extraction for IRIS RAG."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from docx import Document as WordDocument
from pypdf import PdfReader


class DocumentLoaderError(Exception):
    """Raised when a document cannot be loaded or extracted."""


@dataclass
class LoadedDocument:
    """Represents an extracted document."""

    source_path: str
    file_name: str
    file_type: str
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)


class DocumentLoader:
    """Loads supported documents and extracts their text."""

    SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}

    def __init__(self, max_file_size_mb: int = 50) -> None:
        if max_file_size_mb <= 0:
            raise ValueError("Maximum file size must be positive.")

        self.max_file_size_bytes = max_file_size_mb * 1024 * 1024

    def load(self, file_path: str | Path) -> LoadedDocument:
        """Load a supported document and extract its text."""

        path = Path(file_path).expanduser()

        if not path.exists():
            raise DocumentLoaderError(
                f"Document does not exist: {path}"
            )

        if not path.is_file():
            raise DocumentLoaderError(
                f"Path is not a file: {path}"
            )

        extension = path.suffix.lower()

        if extension not in self.SUPPORTED_EXTENSIONS:
            raise DocumentLoaderError(
                f"Unsupported file format: {extension}"
            )

        if path.stat().st_size > self.max_file_size_bytes:
            raise DocumentLoaderError(
                "Document exceeds the maximum allowed file size."
            )

        try:
            if extension == ".pdf":
                content, metadata = self._load_pdf(path)

            elif extension == ".docx":
                content, metadata = self._load_docx(path)

            else:
                content, metadata = self._load_text(path)

            content = self._clean_text(content)

            if not content.strip():
                raise DocumentLoaderError(
                    "No readable text was found in the document."
                )

            metadata["character_count"] = len(content)
            metadata["word_count"] = len(content.split())

            return LoadedDocument(
                source_path=str(path.resolve()),
                file_name=path.name,
                file_type=extension.lstrip("."),
                content=content,
                metadata=metadata,
            )

        except DocumentLoaderError:
            raise

        except Exception as exc:
            raise DocumentLoaderError(
                f"Failed to load {path.name}: {exc}"
            ) from exc

    def _load_pdf(
        self,
        path: Path
    ) -> tuple[str, dict[str, Any]]:
        """Extract text from PDF pages."""

        reader = PdfReader(str(path))

        if reader.is_encrypted:
            raise DocumentLoaderError(
                "Encrypted PDFs are not currently supported."
            )

        pages = [
            page.extract_text() or ""
            for page in reader.pages
        ]

        content = "\n\n".join(pages)

        metadata = {
            "page_count": len(reader.pages),
        }

        return content, metadata

    def _load_docx(
        self,
        path: Path
    ) -> tuple[str, dict[str, Any]]:
        """Extract paragraphs and tables from Word documents."""

        document = WordDocument(str(path))

        parts = []

        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                parts.append(paragraph.text)

        for table in document.tables:
            for row in table.rows:
                cells = [
                    cell.text.strip()
                    for cell in row.cells
                ]

                parts.append(" | ".join(cells))

        content = "\n".join(parts)

        metadata = {
            "paragraph_count": len(document.paragraphs),
            "table_count": len(document.tables),
        }

        return content, metadata

    def _load_text(
        self,
        path: Path
    ) -> tuple[str, dict[str, Any]]:
        """Read TXT and Markdown files."""

        content = path.read_text(
            encoding="utf-8-sig",
            errors="replace"
        )

        metadata = {
            "encoding": "utf-8",
        }

        return content, metadata

    @staticmethod
    def _clean_text(text: str) -> str:
        """Normalize extracted text without removing paragraph boundaries."""

        text = text.replace("\x00", "")
        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")

        lines = [
            line.strip()
            for line in text.split("\n")
        ]

        return "\n".join(lines).strip()
