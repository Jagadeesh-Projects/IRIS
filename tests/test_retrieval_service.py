
import pytest

from iris.rag.retrieval_service import (
    RetrievalError,
    RetrievalService,
    RetrievedChunk,
)
from iris.rag.vector_store import VectorSearchResult


class FakeEmbeddingService:

    def __init__(self, error=None):
        self.error = error
        self.last_query = None

    def embed_text(self, text):
        self.last_query = text

        if self.error:
            raise self.error

        return [0.1, 0.2, 0.3]


class FakeVectorStore:

    def __init__(self, results=None, error=None):
        self.results = results or []
        self.error = error
        self.last_embedding = None
        self.last_top_k = None
        self.last_where = None

    def search(self, query_embedding, top_k, where=None):
        self.last_embedding = query_embedding
        self.last_top_k = top_k
        self.last_where = where

        if self.error:
            raise self.error

        return self.results


@pytest.fixture
def sample_results():
    return [
        VectorSearchResult(
            chunk_id="doc-001:0",
            content="IRIS is a personal AI assistant.",
            metadata={
                "document_id": "doc-001",
                "chunk_index": 0,
                "file_name": "iris.txt",
            },
            distance=0.10,
        ),
        VectorSearchResult(
            chunk_id="doc-001:1",
            content="IRIS uses local language models.",
            metadata={
                "document_id": "doc-001",
                "chunk_index": 1,
                "file_name": "iris.txt",
            },
            distance=0.30,
        ),
        VectorSearchResult(
            chunk_id="doc-002:0",
            content="Another unrelated document.",
            metadata={
                "document_id": "doc-002",
                "chunk_index": 0,
            },
            distance=0.80,
        ),
    ]


@pytest.fixture
def services(sample_results):
    embedding = FakeEmbeddingService()
    store = FakeVectorStore(results=sample_results)

    service = RetrievalService(
        embedding_service=embedding,
        vector_store=store,
    )

    return service, embedding, store


def test_successful_search(services):
    service, embedding, store = services

    results = service.search("What is IRIS?")

    assert len(results) == 3
    assert embedding.last_query == "What is IRIS?"
    assert store.last_embedding == [0.1, 0.2, 0.3]


def test_result_type(services):
    service, _, _ = services

    results = service.search("What is IRIS?")

    assert all(
        isinstance(result, RetrievedChunk)
        for result in results
    )


def test_similarity_calculation(services):
    service, _, _ = services

    results = service.search(
        "What is IRIS?",
        min_similarity=None,
    )

    assert results[0].similarity == pytest.approx(0.90)
    assert results[1].similarity == pytest.approx(0.70)
    assert results[2].similarity == pytest.approx(0.20)


def test_similarity_filter(services):
    service, _, _ = services

    results = service.search(
        "What is IRIS?",
        min_similarity=0.65,
    )

    assert len(results) == 2
    assert all(item.similarity >= 0.65 for item in results)


def test_no_similarity_filter(services):
    service, _, _ = services

    results = service.search(
        "What is IRIS?",
        min_similarity=None,
    )

    assert len(results) == 3


def test_top_k_is_forwarded(services):
    service, _, store = services

    service.search("What is IRIS?", top_k=2)

    assert store.last_top_k == 2


def test_document_filter(services):
    service, _, store = services

    service.search(
        "What is IRIS?",
        document_id="doc-001",
    )

    assert store.last_where == {
        "document_id": "doc-001"
    }


def test_metadata_is_preserved(services):
    service, _, _ = services

    results = service.search("What is IRIS?")

    assert results[0].metadata["file_name"] == "iris.txt"
    assert results[0].metadata["document_id"] == "doc-001"


def test_empty_query_rejected(services):
    service, embedding, _ = services

    with pytest.raises(ValueError):
        service.search("   ")

    assert embedding.last_query is None


def test_non_string_query_rejected(services):
    service, _, _ = services

    with pytest.raises(TypeError):
        service.search(123)


def test_invalid_top_k(services):
    service, _, _ = services

    with pytest.raises(ValueError):
        service.search("IRIS", top_k=0)


def test_non_integer_top_k(services):
    service, _, _ = services

    with pytest.raises(TypeError):
        service.search("IRIS", top_k=2.5)


def test_invalid_similarity(services):
    service, _, _ = services

    with pytest.raises(ValueError):
        service.search("IRIS", min_similarity=1.5)


def test_invalid_document_id(services):
    service, _, _ = services

    with pytest.raises(ValueError):
        service.search("IRIS", document_id="  ")


def test_no_matching_results():
    service = RetrievalService(
        embedding_service=FakeEmbeddingService(),
        vector_store=FakeVectorStore(results=[]),
    )

    results = service.search("Unknown information")

    assert results == []


def test_embedding_error():
    service = RetrievalService(
        embedding_service=FakeEmbeddingService(
            error=ConnectionError("Embedding service unavailable")
        ),
        vector_store=FakeVectorStore(),
    )

    with pytest.raises(RetrievalError):
        service.search("What is IRIS?")


def test_vector_store_error():
    service = RetrievalService(
        embedding_service=FakeEmbeddingService(),
        vector_store=FakeVectorStore(
            error=RuntimeError("Database unavailable")
        ),
    )

    with pytest.raises(RetrievalError):
        service.search("What is IRIS?")


def test_invalid_distance():
    invalid_result = VectorSearchResult(
        chunk_id="doc-001:0",
        content="Test content",
        metadata={},
        distance=float("nan"),
    )

    service = RetrievalService(
        embedding_service=FakeEmbeddingService(),
        vector_store=FakeVectorStore(
            results=[invalid_result]
        ),
    )

    with pytest.raises(RetrievalError):
        service.search("Test query")
