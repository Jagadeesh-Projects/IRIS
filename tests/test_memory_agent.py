
import pytest

from iris.agents.memory_agent import MemoryAgent
from iris.memory.memory_manager import MemoryManager
from iris.memory.short_term import ShortTermMemory
from iris.memory.long_term import LongTermMemory


@pytest.fixture
def agent(tmp_path):

    manager = MemoryManager(
        short_term=ShortTermMemory(),
        long_term=LongTermMemory(tmp_path / "test.db")
    )

    return MemoryAgent(memory_manager=manager)


def test_initialization(agent):
    assert agent.name == "Memory Agent"


def test_remember_information(agent):

    response = agent.execute(
        "Remember that my name is Jagadeesh"
    )

    assert "saved" in response.lower()
    assert agent.memory_manager.long_term.count() == 1


def test_remember_empty_content(agent):

    response = agent.execute("remember")

    assert "what would you like" in response.lower()


def test_recall_information(agent):

    agent.execute("Remember that I am learning Python")

    response = agent.execute(
        "What do you remember about Python?"
    )

    assert "learning Python" in response


def test_recall_unknown_information(agent):

    response = agent.execute(
        "What do you remember about Java?"
    )

    assert "couldn't find" in response.lower()


def test_recall_without_query(agent):

    response = agent.execute("What do you know?")

    assert "what information" in response.lower()


def test_forget_information(agent):

    agent.execute("Remember that I am learning Python")

    response = agent.execute(
        "Forget Python"
    )

    assert "deleted" in response.lower()
    assert agent.memory_manager.long_term.count() == 0


def test_forget_unknown_information(agent):

    response = agent.execute("Forget Java")

    assert "couldn't find" in response.lower()


def test_forget_without_query(agent):

    response = agent.execute("Forget")

    assert "what information" in response.lower()


def test_empty_input(agent):

    with pytest.raises(ValueError):
        agent.execute("")


def test_invalid_input(agent):

    with pytest.raises(ValueError):
        agent.execute(None)


def test_unsupported_request(agent):

    response = agent.execute("Hello IRIS")

    assert "remember, recall, or forget" in response.lower()


def test_memory_persists(agent):

    agent.execute("Remember that my project is IRIS")

    memories = agent.memory_manager.long_term.search("IRIS")

    assert len(memories) == 1
