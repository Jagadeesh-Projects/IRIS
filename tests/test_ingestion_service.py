
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from iris.rag.ingestion_service import (
    DocumentIngestionService,
    DocumentIngestionError,
    IngestionResult,
)


@pytest.fixture
def ingestion_setup(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text(
        "This is a sample document for IRIS.",
        encoding="utf-8"
    )

    loader = Mock()
    loader.load.return_value = SimpleNamespace(
        content="This is a sample document for IRIS.",
        file_name="sample.txt",
        file_type="txt"
    )

    processor = Mock()
    processor.clean.return_value = (
        "This is a sample document for IRIS."
    )
    processor.get_statistics.return_value = SimpleNamespace(
        character_count=37,
        word_count=8,
        line_count=1,
        paragraph_count=1
    )

    chunks = [
        SimpleNamespace(
            content="This is a sample document for IRIS.",
            chunk_index=0,
            start_char=0,
            end_char=37,
            metadata={}
        )
    ]

    chunker = Mock()
    chunker.chunk_text.return_value = chunks

    embedding_service = Mock()
    embedding_service.embed_texts.return_value = [
        [0.1, 0.2, 0.3]
    ]

    vector_store = Mock()

    service = DocumentIngestionService(
        document_loader=loader,
        text_processor=processor,
        text_chunker=chunker,
        embedding_service=embedding_service,
        vector_store=vector_store
    )

    return {
        "service": service,
        "file_path": file_path,
        "loader": loader,
        "processor": processor,
        "chunker": chunker,
        "embedding_service": embedding_service,
        "vector_store": vector_store,
        "chunks": chunks
    }


def test_initialization(ingestion_setup):
    service = ingestion_setup["service"]

    assert isinstance(service, DocumentIngestionService)


def test_successful_ingestion(ingestion_setup):
    setup = ingestion_setup

    result = setup["service"].ingest(
        setup["file_path"]
    )

    assert isinstance(result, IngestionResult)
    assert result.file_name == "sample.txt"
    assert result.file_type == "txt"
    assert result.chunk_count == 1
    assert result.character_count == 37
    assert result.word_count == 8

    setup["loader"].load.assert_called_once()
    setup["processor"].clean.assert_called_once()
    setup["chunker"].chunk_text.assert_called_once()
    setup["embedding_service"].embed_texts.assert_called_once()
    setup["vector_store"].add_chunks.assert_called_once()


def test_document_id_is_unique(ingestion_setup):
    setup = ingestion_setup

    first = setup["service"].ingest(
        setup["file_path"]
    )

    second = setup["service"].ingest(
        setup["file_path"]
    )

    assert first.document_id != second.document_id


def test_empty_path():
    service = DocumentIngestionService(
        document_loader=Mock(),
        text_processor=Mock(),
        text_chunker=Mock(),
        embedding_service=Mock(),
        vector_store=Mock()
    )

    with pytest.raises(ValueError):
        service.ingest("")


def test_missing_document(ingestion_setup, tmp_path):
    missing_path = tmp_path / "missing.txt"

    with pytest.raises(DocumentIngestionError):
        ingestion_setup["service"].ingest(missing_path)


def test_directory_is_rejected(ingestion_setup, tmp_path):
    with pytest.raises(DocumentIngestionError):
        ingestion_setup["service"].ingest(tmp_path)


def test_empty_document_content(ingestion_setup):
    setup = ingestion_setup

    setup["loader"].load.return_value.content = ""

    with pytest.raises(DocumentIngestionError):
        setup["service"].ingest(setup["file_path"])

    setup["embedding_service"].embed_texts.assert_not_called()
    setup["vector_store"].add_chunks.assert_not_called()


def test_whitespace_document_content(ingestion_setup):
    setup = ingestion_setup

    setup["loader"].load.return_value.content = "   \n  "

    with pytest.raises(DocumentIngestionError):
        setup["service"].ingest(setup["file_path"])


def test_empty_cleaned_text(ingestion_setup):
    setup = ingestion_setup

    setup["processor"].clean.return_value = ""

    with pytest.raises(DocumentIngestionError):
        setup["service"].ingest(setup["file_path"])

    setup["chunker"].chunk_text.assert_not_called()


def test_no_chunks_generated(ingestion_setup):
    setup = ingestion_setup

    setup["chunker"].chunk_text.return_value = []

    with pytest.raises(DocumentIngestionError):
        setup["service"].ingest(setup["file_path"])

    setup["embedding_service"].embed_texts.assert_not_called()


def test_embedding_count_mismatch(ingestion_setup):
    setup = ingestion_setup

    setup["embedding_service"].embed_texts.return_value = []

    with pytest.raises(DocumentIngestionError):
        setup["service"].ingest(setup["file_path"])

    setup["vector_store"].add_chunks.assert_not_called()


def test_document_metadata_is_stored(ingestion_setup):
    setup = ingestion_setup

    setup["service"].ingest(setup["file_path"])

    call_kwargs = (
        setup["vector_store"].add_chunks.call_args.kwargs
    )

    metadata = call_kwargs["document_metadata"]

    assert metadata["file_name"] == "sample.txt"
    assert metadata["file_type"] == "txt"
    assert metadata["word_count"] == 8
    assert metadata["character_count"] == 37
    assert metadata["source_path"] == str(
        setup["file_path"].resolve()
    )


def test_chunks_and_embeddings_are_stored(ingestion_setup):
    setup = ingestion_setup

    setup["service"].ingest(setup["file_path"])

    call_kwargs = (
        setup["vector_store"].add_chunks.call_args.kwargs
    )

    assert call_kwargs["chunks"] == setup["chunks"]
    assert call_kwargs["embeddings"] == [[0.1, 0.2, 0.3]]


def test_embedding_failure(ingestion_setup):
    setup = ingestion_setup

    setup["embedding_service"].embed_texts.side_effect = (
        RuntimeError("Embedding service unavailable")
    )

    with pytest.raises(DocumentIngestionError):
        setup["service"].ingest(setup["file_path"])

    setup["vector_store"].add_chunks.assert_not_called()


def test_vector_store_failure(ingestion_setup):
    setup = ingestion_setup

    setup["vector_store"].add_chunks.side_effect = (
        RuntimeError("Database unavailable")
    )

    with pytest.raises(DocumentIngestionError):
        setup["service"].ingest(setup["file_path"])


def test_loader_failure(ingestion_setup):
    setup = ingestion_setup

    setup["loader"].load.side_effect = (
        RuntimeError("Unable to read document")
    )

    with pytest.raises(DocumentIngestionError):
        setup["service"].ingest(setup["file_path"])


def test_invalid_statistics_are_not_silently_ignored(
    ingestion_setup
):
    setup = ingestion_setup

    setup["processor"].get_statistics.side_effect = (
        RuntimeError("Statistics failed")
    )

    with pytest.raises(DocumentIngestionError):
        setup["service"].ingest(setup["file_path"])

    setup["vector_store"].add_chunks.assert_not_called()
