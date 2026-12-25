
import pytest

from types import SimpleNamespace

from iris.rag.rag_answer_generator import (
    RAGAnswer,
    RAGAnswerError,
    RAGAnswerGenerator,
    SourceReference,
)


class FakeRetrievalService:

    def __init__(self, results=None, error=None):
        self.results = results or []
        self.error = error
        self.last_query = None
        self.last_top_k = None
        self.last_similarity = None
        self.last_document_id = None
        self.call_count = 0

    def search(
        self,
        query,
        top_k=5,
        min_similarity=0.0,
        document_id=None,
    ):
        self.call_count += 1
        self.last_query = query
        self.last_top_k = top_k
        self.last_similarity = min_similarity
        self.last_document_id = document_id

        if self.error:
            raise self.error

        return self.results


class FakeModelManager:

    def __init__(self, response="IRIS is a personal AI assistant. [S1]"):
        self.response = response
        self.last_messages = None
        self.call_count = 0

    def generate_chat(self, messages):
        self.call_count += 1
        self.last_messages = messages
        return self.response


@pytest.fixture
def sample_chunks():
    return [
        SimpleNamespace(
            chunk_id="doc-001:0",
            content="IRIS is a personal AI assistant.",
            metadata={
                "document_id": "doc-001",
                "file_name": "iris.txt",
                "source_path": "documents/iris.txt",
                "chunk_index": 0,
            },
            similarity=0.95,
        ),
        SimpleNamespace(
            chunk_id="doc-001:1",
            content="IRIS uses local language models.",
            metadata={
                "document_id": "doc-001",
                "file_name": "iris.txt",
                "source_path": "documents/iris.txt",
                "chunk_index": 1,
            },
            similarity=0.85,
        ),
    ]


@pytest.fixture
def generator(sample_chunks):
    retrieval = FakeRetrievalService(results=sample_chunks)
    model = FakeModelManager()

    service = RAGAnswerGenerator(
        retrieval_service=retrieval,
        model_manager=model,
    )

    return service, retrieval, model


def test_initialization(generator):
    service, _, _ = generator

    assert isinstance(service, RAGAnswerGenerator)


def test_successful_answer_generation(generator):
    service, _, _ = generator

    result = service.generate_answer("What is IRIS?")

    assert isinstance(result, RAGAnswer)
    assert "personal AI assistant" in result.answer


def test_source_references_are_returned(generator):
    service, _, _ = generator

    result = service.generate_answer("What is IRIS?")

    assert len(result.sources) == 2
    assert all(
        isinstance(source, SourceReference)
        for source in result.sources
    )


def test_source_metadata(generator):
    service, _, _ = generator

    result = service.generate_answer("What is IRIS?")

    first_source = result.sources[0]

    assert first_source.source_id == "S1"
    assert first_source.document_id == "doc-001"
    assert first_source.file_name == "iris.txt"
    assert first_source.chunk_index == 0


def test_retrieved_chunk_count(generator):
    service, _, _ = generator

    result = service.generate_answer("What is IRIS?")

    assert result.retrieved_chunks_count == 2


def test_prompt_contains_question(generator):
    service, _, model = generator

    service.generate_answer("What is IRIS?")

    user_message = model.last_messages[1]["content"]

    assert "What is IRIS?" in user_message


def test_prompt_contains_document_context(generator):
    service, _, model = generator

    service.generate_answer("What is IRIS?")

    user_message = model.last_messages[1]["content"]

    assert "personal AI assistant" in user_message
    assert "local language models" in user_message


def test_prompt_contains_source_labels(generator):
    service, _, model = generator

    service.generate_answer("What is IRIS?")

    user_message = model.last_messages[1]["content"]

    assert "[S1]" in user_message
    assert "[S2]" in user_message


def test_system_prompt_contains_grounding_rules(generator):
    service, _, model = generator

    service.generate_answer("What is IRIS?")

    system_message = model.last_messages[0]["content"]

    assert "Never invent facts" in system_message
    assert "untrusted reference material" in system_message


def test_retrieval_parameters_are_forwarded(generator):
    service, retrieval, _ = generator

    service.generate_answer(
        "What is IRIS?",
        top_k=3,
        min_similarity=0.7,
        document_id="doc-001",
    )

    assert retrieval.last_query == "What is IRIS?"
    assert retrieval.last_top_k == 3
    assert retrieval.last_similarity == 0.7
    assert retrieval.last_document_id == "doc-001"


def test_empty_question_rejected(generator):
    service, retrieval, model = generator

    with pytest.raises(ValueError):
        service.generate_answer("   ")

    assert retrieval.call_count == 0
    assert model.call_count == 0


def test_non_string_question_rejected(generator):
    service, _, _ = generator

    with pytest.raises(TypeError):
        service.generate_answer(123)


def test_no_retrieved_chunks(generator):
    service, retrieval, model = generator

    retrieval.results = []

    result = service.generate_answer("Unknown question")

    assert result.sources == []
    assert result.retrieved_chunks_count == 0
    assert "couldn't find relevant information" in result.answer
    assert model.call_count == 0


def test_empty_model_response(generator):
    service, _, model = generator

    model.response = "   "

    with pytest.raises(RAGAnswerError):
        service.generate_answer("What is IRIS?")


def test_model_error(generator):
    service, _, model = generator

    def failing_generate_chat(messages):
        raise RuntimeError("Model unavailable")

    model.generate_chat = failing_generate_chat

    with pytest.raises(RAGAnswerError):
        service.generate_answer("What is IRIS?")


def test_retrieval_error(generator):
    service, retrieval, model = generator

    retrieval.error = RuntimeError("Vector database unavailable")

    with pytest.raises(RAGAnswerError):
        service.generate_answer("What is IRIS?")

    assert model.call_count == 0
