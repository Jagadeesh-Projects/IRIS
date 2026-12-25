
import pytest

from iris.memory.chat_history import ChatHistory
from iris.memory.conversation_manager import ConversationManager


@pytest.fixture
def manager(tmp_path):

    history = ChatHistory(
        db_path=tmp_path / "test_iris.db"
    )

    return ConversationManager(history)


def test_initialization(manager):

    assert manager.active_conversation_id is None


def test_create_conversation(manager):

    conversation = manager.create_conversation("IRIS Project")

    assert conversation["title"] == "IRIS Project"
    assert manager.active_conversation_id == conversation["id"]


def test_get_active_conversation(manager):

    created = manager.create_conversation("Python")

    active = manager.get_active_conversation()

    assert active["id"] == created["id"]


def test_save_message(manager):

    manager.create_conversation()

    message = manager.save_message("user", "Hello IRIS")

    assert message["content"] == "Hello IRIS"


def test_automatic_title(manager):

    manager.create_conversation()

    manager.save_message("user", "Learn Python programming")

    conversation = manager.get_active_conversation()

    assert conversation["title"] == "Learn Python programming"


def test_automatic_title_truncation(manager):

    manager.create_conversation()

    long_message = "A" * 60

    manager.save_message("user", long_message)

    conversation = manager.get_active_conversation()

    assert len(conversation["title"]) == 40
    assert conversation["title"].endswith("...")


def test_get_messages(manager):

    manager.create_conversation()

    manager.save_message("user", "Hello")
    manager.save_message("assistant", "Hi there!")

    messages = manager.get_messages()

    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[1]["role"] == "assistant"


def test_switch_conversation(manager):

    first = manager.create_conversation("First")

    manager.save_message("user", "First message")

    second = manager.create_conversation("Second")

    manager.save_message("user", "Second message")

    messages = manager.switch_conversation(first["id"])

    assert manager.active_conversation_id == first["id"]
    assert messages[0]["content"] == "First message"


def test_switch_nonexistent_conversation(manager):

    with pytest.raises(ValueError):
        manager.switch_conversation(999)


def test_rename_conversation(manager):

    conversation = manager.create_conversation("Old")

    result = manager.rename_conversation("New")

    assert result is True
    assert manager.get_active_conversation()["title"] == "New"


def test_rename_without_active_conversation(manager):

    with pytest.raises(ValueError):
        manager.rename_conversation("New")


def test_delete_conversation(manager):

    conversation = manager.create_conversation("Delete Me")

    result = manager.delete_conversation(conversation["id"])

    assert result is True
    assert manager.active_conversation_id is None


def test_delete_nonexistent_conversation(manager):

    assert manager.delete_conversation(999) is False


def test_delete_active_restores_another(manager):

    first = manager.create_conversation("First")
    second = manager.create_conversation("Second")

    manager.delete_conversation(second["id"])

    assert manager.active_conversation_id == first["id"]


def test_search_chats(manager):

    conversation = manager.create_conversation()

    manager.save_message("user", "Explain machine learning")

    results = manager.search_chats("machine learning")

    assert len(results) == 1
    assert results[0]["conversation_id"] == conversation["id"]


def test_get_all_conversations(manager):

    manager.create_conversation("First")
    manager.create_conversation("Second")

    assert len(manager.get_all_conversations()) == 2


def test_save_message_creates_conversation(manager):

    message = manager.save_message("user", "Hello")

    assert manager.active_conversation_id is not None
    assert message["content"] == "Hello"


def test_conversation_count(manager):

    manager.create_conversation("First")
    manager.create_conversation("Second")

    assert manager.get_conversation_count() == 2


def test_restore_last_conversation(tmp_path):

    history = ChatHistory(
        db_path=tmp_path / "restore.db"
    )

    first = history.create_conversation("First")
    second = history.create_conversation("Second")

    manager = ConversationManager(history)

    assert manager.active_conversation_id == second["id"]


def test_clear_active_conversation(manager):

    manager.create_conversation("Temporary")

    result = manager.clear_active_conversation()

    assert result is True
    assert manager.active_conversation_id is None
