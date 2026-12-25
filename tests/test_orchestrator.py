
import pytest

from iris.core.orchestrator import Orchestrator
from iris.infrastructure.settings import settings


class MockLLMService:

    def __init__(self):
        self.history = []
        self.cleared = False

    def chat(self, user_input):
        self.history.append(user_input)
        return f"AI response to: {user_input}"

    def clear_history(self):
        self.history.clear()
        self.cleared = True


class MockAgent:

    def __init__(self, name="Mock"):
        self.name = name
        self.received_input = None

    def execute(self, user_input, context=None):
        self.received_input = user_input
        return f"{self.name} handled: {user_input}"


def create_orchestrator():

    llm = MockLLMService()

    orchestrator = Orchestrator(
        llm_service=llm,
        register_default_agents=False,
        enable_tool_calling=False,
        enable_chat_history=False
    )

    return orchestrator, llm


def test_initialization():

    orchestrator, _ = create_orchestrator()

    assert orchestrator.llm_service is not None
    assert orchestrator.context_engine is not None
    assert orchestrator.agent_router is not None
    assert orchestrator.planner is not None
    assert orchestrator.event_bus is not None
    assert orchestrator.intent_classifier is not None


def test_register_default_agents(monkeypatch, tmp_path):

    monkeypatch.setattr(settings, "DATA_DIRECTORY", tmp_path)

    orchestrator = Orchestrator(
        llm_service=MockLLMService(),
        enable_tool_calling=False,
        enable_chat_history=False
    )

    agents = orchestrator.get_available_agents()

    assert "conversation" in agents
    assert "memory" in agents
    assert "research" in agents
    assert "task" in agents
    assert "system" in agents


def test_automatic_conversation_routing():

    orchestrator, _ = create_orchestrator()

    agent = MockAgent("Conversation")

    orchestrator.agent_router.register_agent("conversation", agent)

    response = orchestrator.process_request("Explain Python")

    assert response == "Conversation handled: Explain Python"


def test_automatic_task_routing():

    orchestrator, _ = create_orchestrator()

    agent = MockAgent("Task")

    orchestrator.agent_router.register_agent("task", agent)

    response = orchestrator.process_request(
        "Add task: Complete IRIS"
    )

    assert response == "Task handled: Add task: Complete IRIS"


def test_automatic_system_routing():

    orchestrator, _ = create_orchestrator()

    agent = MockAgent("System")

    orchestrator.agent_router.register_agent("system", agent)

    response = orchestrator.process_request("Check CPU usage")

    assert response == "System handled: Check CPU usage"


def test_automatic_research_routing():

    orchestrator, _ = create_orchestrator()

    agent = MockAgent("Research")

    orchestrator.agent_router.register_agent("research", agent)

    response = orchestrator.process_request("Research Generative AI")

    assert response == "Research handled: Research Generative AI"


def test_automatic_memory_routing():

    orchestrator, _ = create_orchestrator()

    agent = MockAgent("Memory")

    orchestrator.agent_router.register_agent("memory", agent)

    response = orchestrator.process_request(
        "Remember my name is Jagadeesh"
    )

    assert response == "Memory handled: Remember my name is Jagadeesh"


def test_explicit_agent_override():

    orchestrator, _ = create_orchestrator()

    conversation = MockAgent("Conversation")
    task = MockAgent("Task")

    orchestrator.agent_router.register_agent("conversation", conversation)
    orchestrator.agent_router.register_agent("task", task)

    response = orchestrator.process_request(
        "Explain Python",
        agent_name="task"
    )

    assert response == "Task handled: Explain Python"


def test_unknown_agent():

    orchestrator, _ = create_orchestrator()

    with pytest.raises(ValueError):
        orchestrator.process_request(
            "Hello",
            agent_name="unknown"
        )


def test_empty_request():

    orchestrator, _ = create_orchestrator()

    with pytest.raises(ValueError):
        orchestrator.process_request("  ")


def test_conversation_history():

    orchestrator, _ = create_orchestrator()

    orchestrator.agent_router.register_agent(
        "conversation",
        MockAgent()
    )

    orchestrator.process_request("Explain Python")

    history = orchestrator.get_conversation_history()

    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"


def test_create_plan():

    orchestrator, _ = create_orchestrator()

    plan = orchestrator.create_plan("Build IRIS")

    assert len(plan) == 1


def test_clear_conversation():

    orchestrator, llm = create_orchestrator()

    orchestrator.agent_router.register_agent(
        "conversation",
        MockAgent()
    )

    orchestrator.process_request("Hello")
    orchestrator.clear_conversation()

    assert orchestrator.get_conversation_history() == []
    assert llm.cleared is True


def test_request_started_event():

    orchestrator, _ = create_orchestrator()

    orchestrator.agent_router.register_agent(
        "system",
        MockAgent()
    )

    received = []

    orchestrator.event_bus.subscribe(
        "request_started",
        lambda data: received.append(data)
    )

    orchestrator.process_request("Check CPU usage")

    assert received[0]["agent"] == "system"


def test_response_generated_event():

    orchestrator, _ = create_orchestrator()

    orchestrator.agent_router.register_agent(
        "conversation",
        MockAgent()
    )

    received = []

    orchestrator.event_bus.subscribe(
        "response_generated",
        lambda data: received.append(data)
    )

    orchestrator.process_request("Explain Python")

    assert received[0]["agent"] == "conversation"


def test_request_failed_event():

    orchestrator, _ = create_orchestrator()

    class FailingAgent:

        def execute(self, user_input, context=None):
            raise RuntimeError("Agent failure")

    orchestrator.agent_router.register_agent(
        "conversation",
        FailingAgent()
    )

    received = []

    orchestrator.event_bus.subscribe(
        "request_failed",
        lambda data: received.append(data)
    )

    with pytest.raises(RuntimeError):
        orchestrator.process_request("Hello")

    assert received[0]["error"] == "Agent failure"
