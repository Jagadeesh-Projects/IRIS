
import pytest

from iris.agents.base_agent import BaseAgent


class DummyAgent(BaseAgent):

    def __init__(self):
        super().__init__(
            name="Dummy Agent",
            description="Agent used for testing."
        )

    def execute(self, user_input, context=None):
        return f"Processed: {user_input}"


def test_agent_initialization():
    agent = DummyAgent()

    assert agent.name == "Dummy Agent"
    assert agent.description == "Agent used for testing."


def test_agent_execution():
    agent = DummyAgent()

    result = agent.execute("Hello IRIS")

    assert result == "Processed: Hello IRIS"


def test_agent_execution_with_context():
    agent = DummyAgent()

    context = {"user": "Jagadeesh"}

    result = agent.execute("Hello", context)

    assert result == "Processed: Hello"


def test_get_info():
    agent = DummyAgent()

    info = agent.get_info()

    assert info["name"] == "Dummy Agent"
    assert info["description"] == "Agent used for testing."


def test_empty_agent_name():
    with pytest.raises(ValueError):
        class InvalidAgent(BaseAgent):
            def execute(self, user_input, context=None):
                return user_input

        InvalidAgent("", "Test description")


def test_abstract_agent_cannot_be_created():
    with pytest.raises(TypeError):
        BaseAgent("Test Agent", "Test description")
