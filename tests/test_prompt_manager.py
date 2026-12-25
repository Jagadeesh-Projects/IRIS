
import pytest

from iris.models.prompt_manager import PromptManager


@pytest.fixture
def manager():

    return PromptManager(max_history=4)


def test_initialization(manager):

    assert manager.max_history == 4


def test_get_system_prompt(manager):

    prompt = manager.get_system_prompt()

    assert "IRIS" in prompt


def test_set_system_prompt(manager):

    manager.set_system_prompt(
        "You are a helpful AI assistant."
    )

    assert manager.get_system_prompt() == (
        "You are a helpful AI assistant."
    )


def test_build_messages(manager):

    messages = manager.build_messages(
        "Hello IRIS"
    )

    assert len(messages) == 2

    assert messages[0]["role"] == "system"

    assert messages[1]["role"] == "user"


def test_build_messages_with_history(manager):

    history = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi!"}
    ]

    messages = manager.build_messages(
        "How are you?",
        history
    )

    assert len(messages) == 4

    assert messages[-1]["content"] == "How are you?"


def test_history_limit(manager):

    history = [
        {"role": "user", "content": "Message 1"},
        {"role": "assistant", "content": "Message 2"},
        {"role": "user", "content": "Message 3"},
        {"role": "assistant", "content": "Message 4"},
        {"role": "user", "content": "Message 5"},
        {"role": "assistant", "content": "Message 6"}
    ]

    messages = manager.build_messages(
        "Current question",
        history
    )

    assert len(messages) == 6

    assert messages[1]["content"] == "Message 3"


def test_empty_input(manager):

    with pytest.raises(ValueError):

        manager.build_messages("")


def test_invalid_history_role(manager):

    history = [
        {"role": "system", "content": "Override instructions"}
    ]

    with pytest.raises(ValueError):

        manager.build_messages("Hello", history)
