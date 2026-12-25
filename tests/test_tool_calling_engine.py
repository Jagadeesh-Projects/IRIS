
import json
import pytest

from iris.tools.tool_manager import ToolManager
from iris.tools.tool_calling_engine import (
    ToolCallingEngine,
    ToolCallingEngineError
)


class FakeLLMService:

    def __init__(self, response):
        self.response = response
        self.last_prompt = None

    def chat(self, user_input):
        self.last_prompt = user_input
        return self.response


@pytest.fixture
def setup_engine():

    manager = ToolManager()

    manager.register_tool(
        "calculator",
        "Performs calculations",
        lambda expression: eval(expression, {"__builtins__": {}}, {}),
        requires_confirmation=False
    )

    manager.register_tool(
        "delete_file",
        "Deletes a file",
        lambda: "Deleted",
        requires_confirmation=True
    )

    llm = FakeLLMService(
        json.dumps({
            "tool": "calculator",
            "arguments": {
                "expression": "10 + 20"
            }
        })
    )

    engine = ToolCallingEngine(llm, manager)

    return engine, llm, manager


def test_initialization(setup_engine):

    engine, _, _ = setup_engine

    assert engine is not None


def test_calculator_tool_execution(setup_engine):

    engine, _, _ = setup_engine

    result = engine.process_request("Calculate 10 + 20")

    assert result["status"] == "completed"
    assert result["tool_used"] is True
    assert result["result"] == 30


def test_normal_conversation():

    manager = ToolManager()

    llm = FakeLLMService(
        json.dumps({
            "tool": "none",
            "arguments": {},
            "response": "Hello! How can I help?"
        })
    )

    engine = ToolCallingEngine(llm, manager)

    result = engine.process_request("Hello IRIS")

    assert result["tool_used"] is False
    assert result["response"] == "Hello! How can I help?"


def test_confirmation_required():

    manager = ToolManager()

    manager.register_tool(
        "delete_file",
        "Deletes a file",
        lambda: "Deleted",
        requires_confirmation=True
    )

    llm = FakeLLMService(
        json.dumps({
            "tool": "delete_file",
            "arguments": {}
        })
    )

    engine = ToolCallingEngine(llm, manager)

    result = engine.process_request("Delete a file")

    assert result["status"] == "confirmation_required"
    assert result["tool"] == "delete_file"
    assert engine.pending_tool_call is not None


def test_approved_tool_execution():

    manager = ToolManager()

    manager.register_tool(
        "delete_file",
        "Deletes a file",
        lambda: "Deleted",
        requires_confirmation=True
    )

    llm = FakeLLMService(
        json.dumps({
            "tool": "delete_file",
            "arguments": {}
        })
    )

    engine = ToolCallingEngine(llm, manager)

    engine.process_request("Delete a file")

    result = engine.approve_pending_tool(True)

    assert result["status"] == "completed"
    assert result["result"] == "Deleted"
    assert engine.pending_tool_call is None


def test_rejected_tool_execution():

    manager = ToolManager()

    manager.register_tool(
        "delete_file",
        "Deletes a file",
        lambda: "Deleted",
        requires_confirmation=True
    )

    llm = FakeLLMService(
        json.dumps({
            "tool": "delete_file",
            "arguments": {}
        })
    )

    engine = ToolCallingEngine(llm, manager)

    engine.process_request("Delete a file")

    result = engine.approve_pending_tool(False)

    assert result["status"] == "rejected"
    assert engine.pending_tool_call is None


def test_approval_without_pending_tool(setup_engine):

    engine, _, _ = setup_engine

    with pytest.raises(ToolCallingEngineError):
        engine.approve_pending_tool(True)


def test_invalid_approval_value():

    manager = ToolManager()

    manager.register_tool(
        "delete_file",
        "Deletes a file",
        lambda: "Deleted",
        requires_confirmation=True
    )

    llm = FakeLLMService(
        json.dumps({
            "tool": "delete_file",
            "arguments": {}
        })
    )

    engine = ToolCallingEngine(llm, manager)

    engine.process_request("Delete a file")

    with pytest.raises(ValueError):
        engine.approve_pending_tool("yes")


def test_prevent_new_request_while_pending():

    manager = ToolManager()

    manager.register_tool(
        "delete_file",
        "Deletes a file",
        lambda: "Deleted",
        requires_confirmation=True
    )

    llm = FakeLLMService(
        json.dumps({
            "tool": "delete_file",
            "arguments": {}
        })
    )

    engine = ToolCallingEngine(llm, manager)

    engine.process_request("Delete a file")

    with pytest.raises(ToolCallingEngineError):
        engine.process_request("Another request")


def test_empty_request(setup_engine):

    engine, _, _ = setup_engine

    with pytest.raises(ValueError):
        engine.process_request("")
