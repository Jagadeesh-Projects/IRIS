
from pathlib import Path

import pytest
from docx import Document as WordDocument

from iris.rag.document_loader import (
    DocumentLoader,
    DocumentLoaderError,
)


@pytest.fixture
def loader():
    return DocumentLoader()


def test_load_txt(loader, tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text(
        "Hello IRIS.\nDocument intelligence test.",
        encoding="utf-8"
    )

    result = loader.load(file_path)

    assert result.file_name == "sample.txt"
    assert result.file_type == "txt"
    assert "Hello IRIS." in result.content
    assert result.metadata["word_count"] == 5


def test_load_markdown(loader, tmp_path):
    file_path = tmp_path / "sample.md"
    file_path.write_text(
        "# IRIS\n\nRAG implementation.",
        encoding="utf-8"
    )

    result = loader.load(file_path)

    assert result.file_type == "md"
    assert "# IRIS" in result.content


def test_load_docx(loader, tmp_path):
    file_path = tmp_path / "sample.docx"

    document = WordDocument()
    document.add_paragraph("Hello IRIS.")
    document.add_paragraph("Document intelligence.")
    document.save(file_path)

    result = loader.load(file_path)

    assert result.file_type == "docx"
    assert "Hello IRIS." in result.content
    assert result.metadata["paragraph_count"] == 2


def test_load_docx_with_table(loader, tmp_path):
    file_path = tmp_path / "table.docx"

    document = WordDocument()
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Name"
    table.cell(0, 1).text = "IRIS"
    document.save(file_path)

    result = loader.load(file_path)

    assert "Name | IRIS" in result.content
    assert result.metadata["table_count"] == 1


def test_missing_file(loader, tmp_path):
    file_path = tmp_path / "missing.txt"

    with pytest.raises(DocumentLoaderError):
        loader.load(file_path)


def test_unsupported_file(loader, tmp_path):
    file_path = tmp_path / "sample.exe"
    file_path.write_text("Not supported")

    with pytest.raises(DocumentLoaderError):
        loader.load(file_path)


def test_empty_document(loader, tmp_path):
    file_path = tmp_path / "empty.txt"
    file_path.write_text("   \n  ")

    with pytest.raises(DocumentLoaderError):
        loader.load(file_path)


def test_file_size_limit(tmp_path):
    loader = DocumentLoader(max_file_size_mb=1)

    file_path = tmp_path / "large.txt"
    file_path.write_bytes(b"A" * (1024 * 1024 + 1))

    with pytest.raises(DocumentLoaderError):
        loader.load(file_path)


def test_invalid_max_file_size():
    with pytest.raises(ValueError):
        DocumentLoader(max_file_size_mb=0)


def test_metadata(loader, tmp_path):
    file_path = tmp_path / "metadata.txt"
    file_path.write_text("IRIS is intelligent.", encoding="utf-8")

    result = loader.load(file_path)

    assert result.metadata["character_count"] > 0
    assert result.metadata["word_count"] == 3
    assert Path(result.source_path).is_absolute()
