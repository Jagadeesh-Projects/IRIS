
import pytest

from iris.tools.tool_manager import ToolManager
from iris.tools.tool_executor import ToolConfirmationRequiredError


@pytest.fixture
def manager():

    return ToolManager()


def test_initialization(manager):

    assert manager.registry is not None
    assert manager.executor is not None
    assert manager.permission_manager is not None


def test_register_tool(manager):

    manager.register_tool(
        "calculator",
        "Adds two numbers",
        lambda a, b: a + b
    )

    assert len(manager.list_tools()) == 1


def test_execute_tool(manager):

    manager.register_tool(
        "calculator",
        "Adds two numbers",
        lambda a, b: a + b
    )

    result = manager.execute_tool(
        "calculator",
        {"a": 10, "b": 20}
    )

    assert result == 30


def test_confirmation_required(manager):

    manager.register_tool(
        "delete",
        "Deletes a file",
        lambda: "Deleted",
        requires_confirmation=True
    )

    with pytest.raises(ToolConfirmationRequiredError):
        manager.execute_tool("delete")


def test_confirmed_execution(manager):

    manager.register_tool(
        "delete",
        "Deletes a file",
        lambda: "Deleted",
        requires_confirmation=True
    )

    result = manager.execute_tool(
        "delete",
        confirmed=True
    )

    assert result == "Deleted"


def test_change_permission(manager):

    manager.register_tool(
        "calculator",
        "Calculates",
        lambda: 100,
        requires_confirmation=True
    )

    manager.set_permission("calculator", False)

    result = manager.execute_tool("calculator")

    assert result == 100


def test_unregister_tool(manager):

    manager.register_tool(
        "calculator",
        "Calculates",
        lambda: 10
    )

    manager.unregister_tool("calculator")

    assert manager.list_tools() == []


def test_clear(manager):

    manager.register_tool(
        "calculator",
        "Calculates",
        lambda: 10
    )

    manager.clear()

    assert manager.list_tools() == []
