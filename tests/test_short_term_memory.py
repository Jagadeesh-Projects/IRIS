
import pytest

from iris.memory.short_term import ShortTermMemory


def test_initialization():
    memory = ShortTermMemory()

    assert memory.count() == 0


def test_add_memory():
    memory = ShortTermMemory()

    result = memory.add_memory("My name is Jagadeesh")

    assert result["content"] == "My name is Jagadeesh"
    assert memory.count() == 1


def test_add_memory_with_metadata():
    memory = ShortTermMemory()

    memory.add_memory(
        "Learning Python",
        memory_type="preference",
        metadata={"subject": "programming"}
    )

    result = memory.get_all()[0]

    assert result["type"] == "preference"
    assert result["metadata"]["subject"] == "programming"


def test_search_memory():
    memory = ShortTermMemory()

    memory.add_memory("I am learning Python")
    memory.add_memory("I am learning Java")

    results = memory.search("Python")

    assert len(results) == 1
    assert results[0]["content"] == "I am learning Python"


def test_search_multiple_terms():
    memory = ShortTermMemory()

    memory.add_memory("I am building an AI assistant")

    results = memory.search("AI assistant")

    assert len(results) == 1


def test_memory_limit():
    memory = ShortTermMemory(max_memories=2)

    memory.add_memory("First")
    memory.add_memory("Second")
    memory.add_memory("Third")

    assert memory.count() == 2
    assert memory.get_all()[0]["content"] == "Second"


def test_clear_memory():
    memory = ShortTermMemory()

    memory.add_memory("Hello IRIS")
    memory.clear()

    assert memory.count() == 0


def test_empty_memory():
    memory = ShortTermMemory()

    with pytest.raises(ValueError):
        memory.add_memory("")


def test_empty_search():
    memory = ShortTermMemory()

    with pytest.raises(ValueError):
        memory.search("")


def test_invalid_memory_limit():
    with pytest.raises(ValueError):
        ShortTermMemory(max_memories=0)


def test_metadata_is_independent():
    memory = ShortTermMemory()

    memory.add_memory(
        "Learning Python",
        metadata={"topic": "Python"}
    )

    result = memory.get_all()
    result[0]["metadata"]["topic"] = "Java"

    assert memory.get_all()[0]["metadata"]["topic"] == "Python"
