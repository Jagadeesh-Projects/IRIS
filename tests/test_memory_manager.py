
import pytest

from iris.memory.memory_manager import MemoryManager
from iris.memory.short_term import ShortTermMemory
from iris.memory.long_term import LongTermMemory


@pytest.fixture
def manager(tmp_path):

    return MemoryManager(
        short_term=ShortTermMemory(),
        long_term=LongTermMemory(tmp_path / "test.db")
    )


def test_initialization(manager):

    assert manager.short_term is not None
    assert manager.long_term is not None


def test_remember_short_term(manager):

    result = manager.remember("Hello IRIS")

    assert result["storage"] == "short_term"
    assert manager.short_term.count() == 1


def test_remember_long_term(manager):

    result = manager.remember(
        "My name is Jagadeesh",
        permanent=True
    )

    assert result["storage"] == "long_term"
    assert manager.long_term.count() == 1


def test_recall_short_term(manager):

    manager.remember("Learning Python")

    result = manager.recall("Python")

    assert len(result["short_term"]) == 1


def test_recall_long_term(manager):

    manager.remember(
        "Learning Python",
        permanent=True
    )

    result = manager.recall("Python")

    assert len(result["long_term"]) == 1


def test_recall_both_memories(manager):

    manager.remember("Learning Python")
    manager.remember("Learning Python", permanent=True)

    result = manager.recall("Python")

    assert len(result["short_term"]) == 1
    assert len(result["long_term"]) == 1


def test_recall_without_short_term(manager):

    manager.remember("Learning Python")

    result = manager.recall(
        "Python",
        include_short_term=False
    )

    assert result["short_term"] == []


def test_get_all_memories(manager):

    manager.remember("Temporary information")
    manager.remember("Permanent information", permanent=True)

    result = manager.get_all_memories()

    assert len(result["short_term"]) == 1
    assert len(result["long_term"]) == 1


def test_forget_short_term(manager):

    manager.remember("Temporary information")

    result = manager.forget(0)

    assert result is True
    assert manager.short_term.count() == 0


def test_forget_long_term(manager):

    saved = manager.remember(
        "Permanent information",
        permanent=True
    )

    memory_id = saved["memory"]["id"]

    result = manager.forget(memory_id, permanent=True)

    assert result is True
    assert manager.long_term.count() == 0


def test_clear_short_term(manager):

    manager.remember("Temporary information")
    manager.clear_short_term()

    assert manager.short_term.count() == 0


def test_clear_long_term(manager):

    manager.remember("Permanent information", permanent=True)
    manager.clear_long_term()

    assert manager.long_term.count() == 0


def test_empty_content(manager):

    with pytest.raises(ValueError):
        manager.remember("")


def test_empty_search(manager):

    with pytest.raises(ValueError):
        manager.recall("")
