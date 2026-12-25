
import pytest

from iris.memory.memory_manager import MemoryManager
from iris.memory.memory_retriever import MemoryRetriever
from iris.memory.short_term import ShortTermMemory
from iris.memory.long_term import LongTermMemory


@pytest.fixture
def retriever(tmp_path):

    manager = MemoryManager(
        short_term=ShortTermMemory(),
        long_term=LongTermMemory(tmp_path / "test.db")
    )

    return MemoryRetriever(manager)


def test_initialization(retriever):
    assert retriever.memory_manager is not None


def test_retrieve_short_term(retriever):

    retriever.memory_manager.remember(
        "I am learning Python"
    )

    results = retriever.retrieve("Python")

    assert len(results) == 1
    assert results[0]["storage"] == "short_term"


def test_retrieve_long_term(retriever):

    retriever.memory_manager.remember(
        "My name is Jagadeesh",
        permanent=True
    )

    results = retriever.retrieve("Jagadeesh")

    assert len(results) == 1
    assert results[0]["storage"] == "long_term"


def test_retrieve_both_memories(retriever):

    retriever.memory_manager.remember("Learning Python")
    retriever.memory_manager.remember(
        "Learning Python",
        permanent=True
    )

    results = retriever.retrieve("Python")

    assert len(results) == 2


def test_relevance_score(retriever):

    retriever.memory_manager.remember(
        "I am learning Python programming"
    )

    results = retriever.retrieve("Python programming")

    assert results[0]["relevance_score"] == 1.0


def test_limit_results(retriever):

    retriever.memory_manager.remember("Python programming")
    retriever.memory_manager.remember("Python development")
    retriever.memory_manager.remember("Python projects")

    results = retriever.retrieve("Python", limit=2)

    assert len(results) == 2


def test_no_matching_memory(retriever):

    retriever.memory_manager.remember("Learning Python")

    results = retriever.retrieve("Java")

    assert results == []


def test_build_memory_context(retriever):

    retriever.memory_manager.remember(
        "I am building an AI assistant called IRIS"
    )

    context = retriever.build_memory_context("IRIS")

    assert "IRIS" in context
    assert "Relevant information" in context


def test_empty_context(retriever):

    context = retriever.build_memory_context("Unknown topic")

    assert context == ""


def test_empty_query(retriever):

    with pytest.raises(ValueError):
        retriever.retrieve("")


def test_invalid_limit(retriever):

    with pytest.raises(ValueError):
        retriever.retrieve("Python", limit=0)


def test_clear(retriever):

    retriever.memory_manager.remember("Temporary memory")
    retriever.clear()

    assert retriever.memory_manager.short_term.count() == 0


def test_invalid_limit_type(retriever):

    with pytest.raises(ValueError):
        retriever.retrieve("Python", limit=1.5)
