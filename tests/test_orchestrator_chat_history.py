
import pytest

from iris.core.orchestrator import Orchestrator
from iris.memory.chat_history import ChatHistory
from iris.memory.conversation_manager import ConversationManager


class MockLLMService:

    def __init__(self):
        self.conversation_history = []
        self.cleared = False

    def chat(self, user_input):
        return f"AI response to: {user_input}"

    def clear_history(self):
        self.conversation_history.clear()
        self.cleared = True


class MockAgent:

    def execute(self, user_input, context=None):
        return f"Handled: {user_input}"


@pytest.fixture
def orchestrator(tmp_path):

    history = ChatHistory(
        db_path=tmp_path / "test_iris.db"
    )

    manager = ConversationManager(history)

    llm = MockLLMService()

    instance = Orchestrator(
        llm_service=llm,
        register_default_agents=False,
        enable_tool_calling=False,
        conversation_manager=manager
    )

    instance.agent_router.register_agent(
        "conversation",
        MockAgent()
    )

    return instance


def test_initial_conversation_created(orchestrator):

    conversation = orchestrator.get_active_conversation()

    assert conversation is not None
    assert conversation["title"] == "New Chat"


def test_user_and_assistant_messages_saved(orchestrator):

    orchestrator.process_request("Hello IRIS")

    messages = orchestrator.get_conversation_history()

    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[1]["role"] == "assistant"

    saved = orchestrator.conversation_manager.get_messages()

    assert len(saved) == 2


def test_new_conversation(orchestrator):

    first = orchestrator.get_active_conversation()

    second = orchestrator.create_conversation("New Chat")

    assert first["id"] != second["id"]
    assert orchestrator.get_conversation_history() == []


def test_switch_conversation(orchestrator):

    first = orchestrator.get_active_conversation()

    orchestrator.process_request("First conversation")

    second = orchestrator.create_conversation("Second")

    orchestrator.process_request("Second conversation")

    orchestrator.switch_conversation(first["id"])

    history = orchestrator.get_conversation_history()

    assert history[0]["content"] == "First conversation"

    orchestrator.switch_conversation(second["id"])

    history = orchestrator.get_conversation_history()

    assert history[0]["content"] == "Second conversation"


def test_rename_conversation(orchestrator):

    orchestrator.get_active_conversation()

    result = orchestrator.rename_conversation(
        "My IRIS Chat"
    )

    assert result is True

    updated = orchestrator.get_active_conversation()

    assert updated["title"] == "My IRIS Chat"


def test_delete_conversation(orchestrator):

    conversation = orchestrator.get_active_conversation()

    result = orchestrator.delete_conversation(
        conversation["id"]
    )

    assert result is True
    assert orchestrator.get_active_conversation() is None


def test_search_chats(orchestrator):

    orchestrator.process_request(
        "Explain machine learning"
    )

    results = orchestrator.search_chats(
        "machine learning"
    )

    # Both user and assistant messages match.
    assert len(results) == 2

    roles = {
        result["role"]
        for result in results
    }

    assert roles == {"user", "assistant"}


def test_clear_starts_new_conversation(orchestrator):

    old_conversation = orchestrator.get_active_conversation()

    orchestrator.process_request("Hello")

    orchestrator.clear_conversation()

    new_conversation = orchestrator.get_active_conversation()

    assert new_conversation["id"] != old_conversation["id"]
    assert orchestrator.get_conversation_history() == []


def test_history_restored_after_restart(tmp_path):

    db_path = tmp_path / "persistent.db"

    history = ChatHistory(db_path=db_path)

    manager = ConversationManager(history)

    llm = MockLLMService()

    first = Orchestrator(
        llm_service=llm,
        register_default_agents=False,
        enable_tool_calling=False,
        conversation_manager=manager
    )

    first.agent_router.register_agent(
        "conversation",
        MockAgent()
    )

    first.process_request(
        "Remember this conversation",
        agent_name="conversation"
    )

    conversation_id = (
        first.get_active_conversation()["id"]
    )

    # Simulate application restart.
    new_manager = ConversationManager(
        ChatHistory(db_path=db_path)
    )

    second = Orchestrator(
        llm_service=MockLLMService(),
        register_default_agents=False,
        enable_tool_calling=False,
        conversation_manager=new_manager
    )

    messages = second.get_conversation_history()

    assert (
        second.get_active_conversation()["id"]
        == conversation_id
    )

    assert (
        messages[0]["content"]
        == "Remember this conversation"
    )
