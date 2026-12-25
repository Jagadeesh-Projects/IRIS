
import pytest

from iris.agents.research_agent import ResearchAgent


class MockLLMService:

    def __init__(self):
        self.last_input = None

    def chat(self, user_input):
        self.last_input = user_input
        return "Research completed successfully."


def test_initialization():

    agent = ResearchAgent(
        llm_service=MockLLMService()
    )

    assert agent.name == "Research Agent"
    assert agent.llm_service is not None


def test_execute():

    agent = ResearchAgent(
        llm_service=MockLLMService()
    )

    response = agent.execute("Research Python")

    assert response == "Research completed successfully."


def test_research_prompt():

    llm = MockLLMService()
    agent = ResearchAgent(llm_service=llm)

    agent.execute("Explain Generative AI")

    assert "Generative AI" in llm.last_input
    assert "IRIS Research Agent" in llm.last_input


def test_execute_with_context():

    llm = MockLLMService()
    agent = ResearchAgent(llm_service=llm)

    agent.execute(
        "Research machine learning",
        context={"level": "beginner"}
    )

    assert "beginner" in llm.last_input


def test_empty_input():

    agent = ResearchAgent(
        llm_service=MockLLMService()
    )

    with pytest.raises(ValueError):
        agent.execute("")


def test_invalid_input():

    agent = ResearchAgent(
        llm_service=MockLLMService()
    )

    with pytest.raises(ValueError):
        agent.execute(None)


def test_llm_failure():

    class FailingLLM:

        def chat(self, user_input):
            raise RuntimeError("Model unavailable")

    agent = ResearchAgent(llm_service=FailingLLM())

    with pytest.raises(RuntimeError):
        agent.execute("Research AI")


def test_empty_llm_response():

    class EmptyLLM:

        def chat(self, user_input):
            return " "

    agent = ResearchAgent(llm_service=EmptyLLM())

    with pytest.raises(RuntimeError):
        agent.execute("Research AI")
