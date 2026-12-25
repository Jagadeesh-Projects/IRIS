
import pytest

from iris.rag.text_chunker import TextChunk
from iris.rag.vector_store import (
    StoredChunk,
    VectorSearchResult,
    VectorStore,
)


@pytest.fixture
def store(tmp_path):
    return VectorStore(
        persist_directory=tmp_path / "test_vectors",
        collection_name="test_documents",
    )


@pytest.fixture
def sample_chunks():
    return [
        TextChunk(
            content="IRIS is a personal AI assistant.",
            chunk_index=0,
            start_char=0,
            end_char=32,
            metadata={"file_name": "iris.txt"},
        ),
        TextChunk(
            content="IRIS uses local language models.",
            chunk_index=1,
            start_char=33,
            end_char=65,
            metadata={"file_name": "iris.txt"},
        ),
    ]


@pytest.fixture
def sample_embeddings():
    return [
        [0.1, 0.2, 0.3],
        [0.2, 0.3, 0.4],
    ]


def test_initialization(store):
    assert store.collection_name == "test_documents"
    assert store.count() == 0


def test_add_chunks(store, sample_chunks, sample_embeddings):
    result = store.add_chunks(
        document_id="doc-001",
        chunks=sample_chunks,
        embeddings=sample_embeddings,
    )

    assert result == 2
    assert store.count() == 2


def test_add_document_metadata(
    store,
    sample_chunks,
    sample_embeddings,
):
    store.add_chunks(
        document_id="doc-001",
        chunks=sample_chunks,
        embeddings=sample_embeddings,
        document_metadata={
            "source_path": "documents/iris.txt",
            "file_type": "txt",
        },
    )

    chunks = store.get_document_chunks("doc-001")

    assert chunks[0].metadata["source_path"] == "documents/iris.txt"
    assert chunks[0].metadata["file_type"] == "txt"


def test_get_document_chunks(
    store,
    sample_chunks,
    sample_embeddings,
):
    store.add_chunks(
        "doc-001",
        sample_chunks,
        sample_embeddings,
    )

    chunks = store.get_document_chunks("doc-001")

    assert len(chunks) == 2
    assert all(isinstance(item, StoredChunk) for item in chunks)
    assert chunks[0].metadata["chunk_index"] == 0
    assert chunks[1].metadata["chunk_index"] == 1


def test_search(
    store,
    sample_chunks,
    sample_embeddings,
):
    store.add_chunks(
        "doc-001",
        sample_chunks,
        sample_embeddings,
    )

    results = store.search(
        query_embedding=[0.1, 0.2, 0.3],
        top_k=2,
    )

    assert len(results) == 2
    assert all(
        isinstance(item, VectorSearchResult)
        for item in results
    )


def test_search_with_metadata_filter(
    store,
    sample_chunks,
    sample_embeddings,
):
    store.add_chunks(
        "doc-001",
        sample_chunks,
        sample_embeddings,
        document_metadata={"file_type": "txt"},
    )

    results = store.search(
        query_embedding=[0.1, 0.2, 0.3],
        top_k=5,
        where={"file_type": "txt"},
    )

    assert len(results) == 2


def test_delete_document(
    store,
    sample_chunks,
    sample_embeddings,
):
    store.add_chunks(
        "doc-001",
        sample_chunks,
        sample_embeddings,
    )

    deleted = store.delete_document("doc-001")

    assert deleted == 2
    assert store.count() == 0


def test_delete_unknown_document(store):
    assert store.delete_document("unknown") == 0


def test_empty_chunks(store):
    result = store.add_chunks(
        document_id="doc-001",
        chunks=[],
        embeddings=[],
    )

    assert result == 0


def test_chunk_embedding_count_mismatch(
    store,
    sample_chunks,
):
    with pytest.raises(ValueError):
        store.add_chunks(
            "doc-001",
            sample_chunks,
            [[0.1, 0.2, 0.3]],
        )


def test_invalid_embedding(store, sample_chunks):
    with pytest.raises(ValueError):
        store.add_chunks(
            "doc-001",
            sample_chunks[:1],
            [[0.1, float("nan")]],
        )


def test_inconsistent_embedding_dimensions(
    store,
    sample_chunks,
):
    with pytest.raises(ValueError):
        store.add_chunks(
            "doc-001",
            sample_chunks,
            [
                [0.1, 0.2],
                [0.1, 0.2, 0.3],
            ],
        )


def test_search_invalid_top_k(store):
    with pytest.raises(ValueError):
        store.search([0.1, 0.2], top_k=0)


def test_search_invalid_vector(store):
    with pytest.raises(ValueError):
        store.search([0.1, float("inf")])


def test_document_id_validation(store):
    with pytest.raises(ValueError):
        store.get_document_chunks("")

    with pytest.raises(ValueError):
        store.delete_document("")


def test_metadata_preservation(
    store,
    sample_chunks,
    sample_embeddings,
):
    store.add_chunks(
        "doc-001",
        sample_chunks,
        sample_embeddings,
    )

    chunks = store.get_document_chunks("doc-001")

    assert chunks[0].metadata["file_name"] == "iris.txt"
    assert chunks[0].metadata["document_id"] == "doc-001"


def test_upsert_updates_existing_chunks(
    store,
    sample_chunks,
    sample_embeddings,
):
    store.add_chunks(
        "doc-001",
        sample_chunks,
        sample_embeddings,
    )

    updated_chunk = [
        TextChunk(
            content="Updated IRIS document content.",
            chunk_index=0,
            start_char=0,
            end_char=30,
        )
    ]

    store.add_chunks(
        "doc-001",
        updated_chunk,
        [[0.5, 0.6, 0.7]],
    )

    chunks = store.get_document_chunks("doc-001")

    assert store.count() == 2
    assert chunks[0].content == "Updated IRIS document content."
