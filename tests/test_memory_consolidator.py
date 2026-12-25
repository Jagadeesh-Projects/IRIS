
import pytest

from iris.memory.memory_manager import MemoryManager
from iris.memory.memory_consolidator import MemoryConsolidator
from iris.memory.short_term import ShortTermMemory
from iris.memory.long_term import LongTermMemory


@pytest.fixture
def consolidator(tmp_path):

    manager = MemoryManager(
        short_term=ShortTermMemory(),
        long_term=LongTermMemory(tmp_path / "test.db")
    )

    return MemoryConsolidator(manager)


def test_initialization(consolidator):

    assert consolidator.memory_manager is not None


def test_get_pending_count(consolidator):

    assert consolidator.get_pending_count() == 0


def test_get_pending_memories(consolidator):

    consolidator.memory_manager.remember("Learning Python")

    memories = consolidator.get_pending_memories()

    assert len(memories) == 1
    assert memories[0]["content"] == "Learning Python"


def test_consolidate_single_memory(consolidator):

    consolidator.memory_manager.remember(
        "My name is Jagadeesh",
        memory_type="personal"
    )

    result = consolidator.consolidate_memory(0)

    assert result["content"] == "My name is Jagadeesh"
    assert result["type"] == "personal"
    assert consolidator.get_pending_count() == 0
    assert consolidator.memory_manager.long_term.count() == 1


def test_consolidate_all(consolidator):

    consolidator.memory_manager.remember("Learning Python")
    consolidator.memory_manager.remember("Building IRIS")

    results = consolidator.consolidate_all()

    assert len(results) == 2
    assert consolidator.get_pending_count() == 0
    assert consolidator.memory_manager.long_term.count() == 2


def test_consolidate_empty_memory(consolidator):

    results = consolidator.consolidate_all()

    assert results == []
    assert consolidator.memory_manager.long_term.count() == 0


def test_invalid_memory_index(consolidator):

    with pytest.raises(IndexError):
        consolidator.consolidate_memory(0)


def test_negative_memory_index(consolidator):

    consolidator.memory_manager.remember("Learning Python")

    with pytest.raises(IndexError):
        consolidator.consolidate_memory(-1)


def test_invalid_index_type(consolidator):

    with pytest.raises(ValueError):
        consolidator.consolidate_memory("0")


def test_consolidated_memory_is_searchable(consolidator):

    consolidator.memory_manager.remember(
        "I am building an AI assistant called IRIS"
    )

    consolidator.consolidate_memory(0)

    results = consolidator.memory_manager.long_term.search("IRIS")

    assert len(results) == 1
    assert "IRIS" in results[0]["content"]
