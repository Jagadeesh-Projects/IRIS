
import pytest

from iris.tools.tool_manager import ToolManager
from iris.tools.default_tools import DefaultTools


@pytest.fixture
def setup_tools():

    manager = ToolManager()
    default_tools = DefaultTools(manager)

    return manager, default_tools


def test_default_tools_initialization(setup_tools):

    manager, default_tools = setup_tools

    assert default_tools is not None
    assert manager.registry.has_tool("calculator")


def test_calculator_registration(setup_tools):

    manager, _ = setup_tools

    assert manager.registry.has_tool("calculator")


def test_calculator_execution(setup_tools):

    manager, _ = setup_tools

    result = manager.execute_tool(
        "calculator",
        {"expression": "10 + 20"}
    )

    assert result == 30


def test_complex_calculation(setup_tools):

    manager, _ = setup_tools

    result = manager.execute_tool(
        "calculator",
        {"expression": "(10 + 20) * 5"}
    )

    assert result == 150



def test_list_default_tools(setup_tools):

    manager, default_tools = setup_tools

    tools = default_tools.get_registered_tools()

    assert len(tools) == 8

    tool_names = [tool["name"] for tool in tools]

    assert "calculator" in tool_names
    assert "get_current_datetime" in tool_names
    assert "get_current_date" in tool_names
    assert "get_current_time" in tool_names
    assert "list_files" in tool_names
    assert "search_files" in tool_names
    assert "read_file" in tool_names
    assert "open_application" in tool_names



def test_calculator_requires_no_confirmation(setup_tools):

    manager, _ = setup_tools

    permission = manager.permission_manager.get_permission(
        "calculator"
    )

    assert permission["requires_confirmation"] is False
