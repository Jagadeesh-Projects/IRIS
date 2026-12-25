
import pytest

from iris.core.intent_classifier import IntentClassifier


@pytest.fixture
def classifier():
    return IntentClassifier()


def test_initialization(classifier):
    assert classifier is not None


@pytest.mark.parametrize(
    "message",
    [
        "Remember my name is Jagadeesh",
        "What do you remember about Python?",
        "Forget my old project",
        "Recall my preferences",
        "Save this information"
    ]
)
def test_memory_intent(classifier, message):
    assert classifier.classify(message) == "memory"


@pytest.mark.parametrize(
    "message",
    [
        "Add task: Complete IRIS",
        "Create task: Learn Python",
        "Show tasks",
        "Complete task 1",
        "Delete task 2"
    ]
)
def test_task_intent(classifier, message):
    assert classifier.classify(message) == "task"


@pytest.mark.parametrize(
    "message",
    [
        "Check CPU usage",
        "Show RAM usage",
        "Check disk usage",
        "Show system information",
        "Check system uptime"
    ]
)
def test_system_intent(classifier, message):
    assert classifier.classify(message) == "system"


@pytest.mark.parametrize(
    "message",
    [
        "Research Generative AI",
        "Investigate machine learning",
        "Compare Python and Java",
        "Show latest developments in AI"
    ]
)
def test_research_intent(classifier, message):
    assert classifier.classify(message) == "research"


@pytest.mark.parametrize(
    "message",
    [
        "Hello IRIS",
        "Explain Python",
        "What is machine learning?",
        "Write a Java program"
    ]
)
def test_conversation_intent(classifier, message):
    assert classifier.classify(message) == "conversation"


def test_empty_input(classifier):
    with pytest.raises(ValueError):
        classifier.classify("")


def test_invalid_input(classifier):
    with pytest.raises(ValueError):
        classifier.classify(None)
