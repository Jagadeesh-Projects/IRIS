
import pytest

from iris.core.agent_router import AgentRouter


class DummyAgent:

    def execute(self, user_input, context=None):
        return f"Handled: {user_input}"


def test_initialization():
    router = AgentRouter()

    assert router.get_registered_agents() == []


def test_register_agent():
    router = AgentRouter()
    agent = DummyAgent()

    router.register_agent("conversation", agent)

    assert "conversation" in router.get_registered_agents()


def test_get_agent():
    router = AgentRouter()
    agent = DummyAgent()

    router.register_agent("conversation", agent)

    assert router.get_agent("conversation") is agent


def test_duplicate_agent():
    router = AgentRouter()

    router.register_agent("conversation", DummyAgent())

    with pytest.raises(ValueError):
        router.register_agent("conversation", DummyAgent())


def test_unregister_agent():
    router = AgentRouter()

    router.register_agent("conversation", DummyAgent())
    router.unregister_agent("conversation")

    assert router.get_registered_agents() == []


def test_get_unknown_agent():
    router = AgentRouter()

    with pytest.raises(ValueError):
        router.get_agent("unknown")


def test_route_agent():
    router = AgentRouter()

    router.register_agent("conversation", DummyAgent())

    result = router.route(
        "conversation",
        "Hello IRIS"
    )

    assert result == "Handled: Hello IRIS"


def test_route_with_context():
    router = AgentRouter()
    agent = DummyAgent()

    router.register_agent("conversation", agent)

    result = router.route(
        "conversation",
        "Hello",
        {"user": "Jagadeesh"}
    )

    assert result == "Handled: Hello"


def test_empty_agent_name():
    router = AgentRouter()

    with pytest.raises(ValueError):
        router.register_agent("", DummyAgent())


def test_register_none():
    router = AgentRouter()

    with pytest.raises(ValueError):
        router.register_agent("conversation", None)
