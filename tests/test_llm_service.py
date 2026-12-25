
import pytest

from iris.models.llm_service import LLMService


class MockModelManager:

    def generate_chat(self, messages):

        user_message = messages[-1]["content"]

        if user_message == "My name is Jagadeesh":
            return "Nice to meet you, Jagadeesh!"

        if user_message == "What is my name?":
            return "Your name is Jagadeesh."

        return "Hello from IRIS!"


@pytest.fixture
def service():

    return LLMService(
        model_manager=MockModelManager()
    )


def test_initialization(service):

    assert service.conversation_history == []


def test_chat_response(service):

    response = service.chat("Hello IRIS")

    assert response == "Hello from IRIS!"


def test_conversation_history(service):

    service.chat("Hello IRIS")

    history = service.get_history()

    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"


def test_context_maintenance(service):

    service.chat("My name is Jagadeesh")

    response = service.chat("What is my name?")

    assert response == "Your name is Jagadeesh."


def test_clear_history(service):

    service.chat("Hello IRIS")

    service.clear_history()

    assert service.get_history() == []


def test_empty_input(service):

    with pytest.raises(ValueError):
        service.chat("")


def test_history_is_copied(service):

    service.chat("Hello IRIS")

    history = service.get_history()
    history.clear()

    assert len(service.get_history()) == 2
