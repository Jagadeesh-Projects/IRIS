
import pytest

from iris.agents.conversation_agent import ConversationAgent


class MockLLMService:

    def chat(self, user_input):
        return f"IRIS response: {user_input}"


def test_initialization():

    agent = ConversationAgent(
        llm_service=MockLLMService()
    )

    assert agent.name == "Conversation Agent"
    assert agent.llm_service is not None


def test_execute():

    agent = ConversationAgent(
        llm_service=MockLLMService()
    )

    response = agent.execute("Hello IRIS")

    assert response == "IRIS response: Hello IRIS"


def test_execute_with_whitespace():

    agent = ConversationAgent(
        llm_service=MockLLMService()
    )

    response = agent.execute("  Hello IRIS  ")

    assert response == "IRIS response: Hello IRIS"


def test_empty_input():

    agent = ConversationAgent(
        llm_service=MockLLMService()
    )

    with pytest.raises(ValueError):
        agent.execute("")


def test_invalid_input():

    agent = ConversationAgent(
        llm_service=MockLLMService()
    )

    with pytest.raises(ValueError):
        agent.execute(None)


def test_llm_failure():

    class FailingLLMService:

        def chat(self, user_input):
            raise RuntimeError("Model unavailable")

    agent = ConversationAgent(
        llm_service=FailingLLMService()
    )

    with pytest.raises(RuntimeError):
        agent.execute("Hello")
