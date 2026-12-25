
import pytest

from iris.tools.tool_registry import (
    ToolRegistry,
    ToolNotFoundError,
    ToolAlreadyExistsError
)


def sample_function():
    return "Success"


@pytest.fixture
def registry():
    return ToolRegistry()


def test_register_tool(registry):

    tool = registry.register(
        "sample",
        "Sample tool",
        sample_function
    )

    assert tool.name == "sample"
    assert registry.count() == 1


def test_duplicate_tool(registry):

    registry.register("sample", "Sample tool", sample_function)

    with pytest.raises(ToolAlreadyExistsError):
        registry.register("sample", "Duplicate", sample_function)


def test_get_tool(registry):

    registry.register("sample", "Sample tool", sample_function)

    tool = registry.get_tool("sample")

    assert tool.function() == "Success"


def test_missing_tool(registry):

    with pytest.raises(ToolNotFoundError):
        registry.get_tool("unknown")


def test_unregister_tool(registry):

    registry.register("sample", "Sample tool", sample_function)

    registry.unregister("sample")

    assert registry.count() == 0


def test_list_tools(registry):

    registry.register("sample", "Sample tool", sample_function)

    tools = registry.list_tools()

    assert len(tools) == 1
    assert tools[0]["name"] == "sample"


def test_has_tool(registry):

    registry.register("sample", "Sample tool", sample_function)

    assert registry.has_tool("sample")
    assert not registry.has_tool("unknown")


def test_clear_registry(registry):

    registry.register("sample", "Sample tool", sample_function)

    registry.clear()

    assert registry.count() == 0
