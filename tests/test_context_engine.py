
import pytest

from iris.core.context_engine import ContextEngine


def test_initialization():
    engine = ContextEngine()

    assert engine.max_history == 10
    assert engine.get_history() == []


def test_add_message():
    engine = ContextEngine()

    engine.add_message("user", "Hello IRIS")

    assert len(engine.get_history()) == 1
    assert engine.get_history()[0]["content"] == "Hello IRIS"


def test_add_assistant_message():
    engine = ContextEngine()

    engine.add_message("assistant", "Hello!")

    assert engine.get_history()[0]["role"] == "assistant"


def test_invalid_role():
    engine = ContextEngine()

    with pytest.raises(ValueError):
        engine.add_message("system", "Hello")


def test_empty_message():
    engine = ContextEngine()

    with pytest.raises(ValueError):
        engine.add_message("user", "  ")


def test_history_limit():
    engine = ContextEngine(max_history=2)

    engine.add_message("user", "Message 1")
    engine.add_message("assistant", "Message 2")
    engine.add_message("user", "Message 3")

    assert len(engine.get_history()) == 2
    assert engine.get_history()[0]["content"] == "Message 2"


def test_build_context():
    engine = ContextEngine()

    engine.add_message("user", "My name is Jagadeesh")

    context = engine.build_context(
        "What is my name?",
        {"source": "conversation"}
    )

    assert context["user_input"] == "What is my name?"
    assert len(context["conversation_history"]) == 1
    assert context["additional_context"]["source"] == "conversation"


def test_clear_history():
    engine = ContextEngine()

    engine.add_message("user", "Hello")
    engine.clear_history()

    assert engine.get_history() == []


def test_invalid_max_history():
    with pytest.raises(ValueError):
        ContextEngine(max_history=0)
