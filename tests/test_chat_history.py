
import pytest

from iris.memory.chat_history import ChatHistory


@pytest.fixture
def chat_history(tmp_path):

    db_path = tmp_path / "test_iris.db"

    return ChatHistory(db_path=db_path)


def test_initialization(chat_history):

    assert chat_history.db_path.exists()


def test_create_conversation(chat_history):

    conversation = chat_history.create_conversation(
        "Python Learning"
    )

    assert conversation["id"] is not None
    assert conversation["title"] == "Python Learning"
    assert conversation["message_count"] == 0


def test_create_conversation_empty_title(chat_history):

    with pytest.raises(ValueError):
        chat_history.create_conversation(" ")


def test_get_conversation(chat_history):

    created = chat_history.create_conversation("IRIS Project")

    conversation = chat_history.get_conversation(
        created["id"]
    )

    assert conversation["title"] == "IRIS Project"


def test_get_nonexistent_conversation(chat_history):

    assert chat_history.get_conversation(999) is None


def test_get_all_conversations(chat_history):

    chat_history.create_conversation("Chat 1")
    chat_history.create_conversation("Chat 2")

    conversations = chat_history.get_all_conversations()

    assert len(conversations) == 2


def test_add_message(chat_history):

    conversation = chat_history.create_conversation()

    message = chat_history.add_message(
        conversation["id"],
        "user",
        "Hello IRIS"
    )

    assert message["role"] == "user"
    assert message["content"] == "Hello IRIS"


def test_add_message_invalid_content(chat_history):

    conversation = chat_history.create_conversation()

    with pytest.raises(ValueError):
        chat_history.add_message(
            conversation["id"],
            "user",
            " "
        )


def test_add_message_nonexistent_conversation(chat_history):

    with pytest.raises(ValueError):
        chat_history.add_message(
            999,
            "user",
            "Hello"
        )


def test_get_messages(chat_history):

    conversation = chat_history.create_conversation()

    chat_history.add_message(
        conversation["id"],
        "user",
        "Hello"
    )

    chat_history.add_message(
        conversation["id"],
        "assistant",
        "Hello! How can I help?"
    )

    messages = chat_history.get_messages(
        conversation["id"]
    )

    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[1]["role"] == "assistant"


def test_rename_conversation(chat_history):

    conversation = chat_history.create_conversation(
        "Old Title"
    )

    result = chat_history.rename_conversation(
        conversation["id"],
        "New Title"
    )

    updated = chat_history.get_conversation(
        conversation["id"]
    )

    assert result is True
    assert updated["title"] == "New Title"


def test_rename_nonexistent_conversation(chat_history):

    result = chat_history.rename_conversation(
        999,
        "New Title"
    )

    assert result is False


def test_rename_empty_title(chat_history):

    conversation = chat_history.create_conversation()

    with pytest.raises(ValueError):
        chat_history.rename_conversation(
            conversation["id"],
            " "
        )


def test_delete_conversation(chat_history):

    conversation = chat_history.create_conversation()

    result = chat_history.delete_conversation(
        conversation["id"]
    )

    assert result is True
    assert chat_history.get_conversation(
        conversation["id"]
    ) is None


def test_delete_cascades_messages(chat_history):

    conversation = chat_history.create_conversation()

    chat_history.add_message(
        conversation["id"],
        "user",
        "Hello"
    )

    chat_history.delete_conversation(
        conversation["id"]
    )

    assert chat_history.get_messages(
        conversation["id"]
    ) == []


def test_search_chats(chat_history):

    conversation = chat_history.create_conversation(
        "Python"
    )

    chat_history.add_message(
        conversation["id"],
        "user",
        "Explain Python programming"
    )

    results = chat_history.search_chats("Python")

    assert len(results) == 1
    assert results[0]["conversation_id"] == conversation["id"]


def test_search_empty_query(chat_history):

    with pytest.raises(ValueError):
        chat_history.search_chats(" ")


def test_search_escapes_wildcards(chat_history):

    conversation = chat_history.create_conversation()

    chat_history.add_message(
        conversation["id"],
        "user",
        "100% completed"
    )

    assert len(chat_history.search_chats("%")) == 1
    assert len(chat_history.search_chats("100")) == 1
    assert len(chat_history.search_chats("completed")) == 1


def test_clear_all(chat_history):

    conversation = chat_history.create_conversation()

    chat_history.add_message(
        conversation["id"],
        "user",
        "Hello"
    )

    chat_history.clear_all()

    assert chat_history.conversation_count() == 0


def test_conversation_count(chat_history):

    chat_history.create_conversation("Chat 1")
    chat_history.create_conversation("Chat 2")
    chat_history.create_conversation("Chat 3")

    assert chat_history.conversation_count() == 3


def test_message_updates_conversation_timestamp(chat_history):

    conversation = chat_history.create_conversation()

    old_timestamp = conversation["updated_at"]

    chat_history.add_message(
        conversation["id"],
        "user",
        "Hello"
    )

    updated = chat_history.get_conversation(
        conversation["id"]
    )

    assert updated["updated_at"] >= old_timestamp
