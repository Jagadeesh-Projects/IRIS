
import pytest

from iris.memory.long_term import LongTermMemory


@pytest.fixture
def memory(tmp_path):
    return LongTermMemory(tmp_path / "test_iris.db")


def test_initialization(memory):
    assert memory.count() == 0


def test_add_memory(memory):
    result = memory.add_memory("My name is Jagadeesh")

    assert result["content"] == "My name is Jagadeesh"
    assert result["type"] == "general"
    assert memory.count() == 1


def test_add_memory_with_type(memory):
    result = memory.add_memory(
        "Learning Python",
        memory_type="preference"
    )

    assert result["type"] == "preference"


def test_get_memory(memory):
    saved = memory.add_memory("Hello IRIS")

    result = memory.get_memory(saved["id"])

    assert result["content"] == "Hello IRIS"


def test_get_unknown_memory(memory):
    assert memory.get_memory(999) is None


def test_get_all(memory):
    memory.add_memory("First memory")
    memory.add_memory("Second memory")

    assert len(memory.get_all()) == 2


def test_search(memory):
    memory.add_memory("I am learning Python")
    memory.add_memory("I am learning Java")

    results = memory.search("Python")

    assert len(results) == 1
    assert results[0]["content"] == "I am learning Python"


def test_search_is_case_insensitive(memory):
    memory.add_memory("Learning Python")

    assert len(memory.search("python")) == 1


def test_delete_memory(memory):
    saved = memory.add_memory("Temporary memory")

    assert memory.delete_memory(saved["id"]) is True
    assert memory.count() == 0


def test_delete_unknown_memory(memory):
    assert memory.delete_memory(999) is False


def test_clear(memory):
    memory.add_memory("First")
    memory.add_memory("Second")

    memory.clear()

    assert memory.count() == 0


def test_empty_content(memory):
    with pytest.raises(ValueError):
        memory.add_memory("")


def test_empty_memory_type(memory):
    with pytest.raises(ValueError):
        memory.add_memory("Hello", memory_type=" ")


def test_empty_search(memory):
    with pytest.raises(ValueError):
        memory.search("")


def test_persistence(tmp_path):
    database = tmp_path / "persistent.db"

    first_instance = LongTermMemory(database)
    first_instance.add_memory("My name is Jagadeesh")

    second_instance = LongTermMemory(database)

    assert second_instance.count() == 1
    assert second_instance.search("Jagadeesh")[0]["content"] == (
        "My name is Jagadeesh"
    )
