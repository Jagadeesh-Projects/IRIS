
import pytest

from iris.rag.embedding_service import (
    EmbeddingError,
    EmbeddingService,
)


class FakeOllamaClient:
    """Mock Ollama client for testing."""

    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.last_model = None
        self.last_input = None
        self.call_count = 0

    def embed(self, model, input):
        self.call_count += 1
        self.last_model = model
        self.last_input = input

        if self.error:
            raise self.error

        if self.response is not None:
            return self.response

        texts = [input] if isinstance(input, str) else input

        return {
            "embeddings": [
                [float(len(text)), 0.5]
                for text in texts
            ]
        }


def test_initialization():
    client = FakeOllamaClient()

    service = EmbeddingService(client=client)

    assert service.model == "nomic-embed-text"
    assert service.host == "http://localhost:11434"


def test_custom_model():
    service = EmbeddingService(
        model="custom-model",
        client=FakeOllamaClient(),
    )

    assert service.model == "custom-model"


def test_embed_single_text():
    client = FakeOllamaClient()
    service = EmbeddingService(client=client)

    result = service.embed_text("Hello IRIS")

    assert result == [10.0, 0.5]
    assert len(result) == 2


def test_correct_model_is_used():
    client = FakeOllamaClient()

    service = EmbeddingService(
        model="nomic-embed-text",
        client=client,
    )

    service.embed_text("IRIS assistant")

    assert client.last_model == "nomic-embed-text"


def test_embed_multiple_texts():
    client = FakeOllamaClient()
    service = EmbeddingService(client=client)

    result = service.embed_texts([
        "Hello IRIS",
        "Document intelligence",
    ])

    assert len(result) == 2
    assert result[0] == [10.0, 0.5]
    assert result[1] == [21.0, 0.5]


def test_empty_batch():
    client = FakeOllamaClient()
    service = EmbeddingService(client=client)

    assert service.embed_texts([]) == []
    assert client.call_count == 0


def test_empty_text_rejected():
    service = EmbeddingService(
        client=FakeOllamaClient()
    )

    with pytest.raises(ValueError):
        service.embed_text("   ")


def test_non_string_text_rejected():
    service = EmbeddingService(
        client=FakeOllamaClient()
    )

    with pytest.raises(TypeError):
        service.embed_text(123)


def test_invalid_batch_input():
    service = EmbeddingService(
        client=FakeOllamaClient()
    )

    with pytest.raises(TypeError):
        service.embed_texts("Hello IRIS")


def test_missing_embeddings_response():
    client = FakeOllamaClient(response={})

    service = EmbeddingService(client=client)

    with pytest.raises(EmbeddingError):
        service.embed_text("Hello IRIS")


def test_wrong_embedding_count():
    client = FakeOllamaClient(
        response={"embeddings": [[0.1, 0.2]]}
    )

    service = EmbeddingService(client=client)

    with pytest.raises(EmbeddingError):
        service.embed_texts(["Hello", "IRIS"])


def test_empty_embedding_vector():
    client = FakeOllamaClient(
        response={"embeddings": [[]]}
    )

    service = EmbeddingService(client=client)

    with pytest.raises(EmbeddingError):
        service.embed_text("Hello IRIS")


def test_inconsistent_embedding_dimensions():
    client = FakeOllamaClient(
        response={
            "embeddings": [
                [0.1, 0.2],
                [0.3, 0.4, 0.5],
            ]
        }
    )

    service = EmbeddingService(client=client)

    with pytest.raises(EmbeddingError):
        service.embed_texts(["Hello", "IRIS"])


def test_non_finite_embedding_value():
    client = FakeOllamaClient(
        response={
            "embeddings": [
                [float("nan"), 0.5]
            ]
        }
    )

    service = EmbeddingService(client=client)

    with pytest.raises(EmbeddingError):
        service.embed_text("Hello IRIS")


def test_ollama_connection_error():
    client = FakeOllamaClient(
        error=ConnectionError("Ollama is unavailable")
    )

    service = EmbeddingService(client=client)

    with pytest.raises(EmbeddingError):
        service.embed_text("Hello IRIS")


def test_invalid_model_name():
    with pytest.raises(ValueError):
        EmbeddingService(model="  ")


def test_invalid_host():
    with pytest.raises(ValueError):
        EmbeddingService(
            host=" ",
            client=FakeOllamaClient(),
        )
