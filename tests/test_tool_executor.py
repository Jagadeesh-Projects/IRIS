
import pytest

from iris.tools.tool_registry import ToolRegistry
from iris.tools.tool_executor import (
    ToolExecutor,
    ToolExecutionError,
    ToolConfirmationRequiredError
)


@pytest.fixture
def setup_executor():

    registry = ToolRegistry()

    def add_numbers(a, b):
        return a + b

    registry.register(
        name="calculator",
        description="Adds two numbers",
        function=add_numbers
    )

    executor = ToolExecutor(registry)

    return executor, registry


def test_execute_tool(setup_executor):

    executor, _ = setup_executor

    result = executor.execute(
        "calculator",
        {"a": 10, "b": 20}
    )

    assert result == 30


def test_execute_with_no_arguments():

    registry = ToolRegistry()

    registry.register(
        "hello",
        "Returns greeting",
        lambda: "Hello IRIS"
    )

    executor = ToolExecutor(registry)

    assert executor.execute("hello") == "Hello IRIS"


def test_unknown_tool(setup_executor):

    executor, _ = setup_executor

    from iris.tools.tool_registry import ToolNotFoundError

    with pytest.raises(ToolNotFoundError):
        executor.execute("unknown")


def test_invalid_arguments(setup_executor):

    executor, _ = setup_executor

    with pytest.raises(ToolExecutionError):
        executor.execute("calculator", ["invalid"])


def test_tool_execution_failure():

    registry = ToolRegistry()

    def failing_tool():
        raise RuntimeError("Something failed")

    registry.register(
        "failing",
        "A failing tool",
        failing_tool
    )

    executor = ToolExecutor(registry)

    with pytest.raises(ToolExecutionError):
        executor.execute("failing")


def test_confirmation_required():

    registry = ToolRegistry()

    registry.register(
        "delete_file",
        "Deletes a file",
        lambda: "Deleted",
        requires_confirmation=True
    )

    executor = ToolExecutor(registry)

    with pytest.raises(ToolConfirmationRequiredError):
        executor.execute("delete_file")


def test_confirmed_execution():

    registry = ToolRegistry()

    registry.register(
        "delete_file",
        "Deletes a file",
        lambda: "Deleted",
        requires_confirmation=True
    )

    executor = ToolExecutor(registry)

    result = executor.execute(
        "delete_file",
        confirmed=True
    )

    assert result == "Deleted"
