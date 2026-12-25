
import pytest

from iris.tools.tool_registry import ToolRegistry
from iris.tools.tool_prompt_builder import ToolPromptBuilder


@pytest.fixture
def builder():

    registry = ToolRegistry()

    registry.register(
        "calculator",
        "Performs calculations",
        lambda expression: expression,
        parameters={
            "expression": {
                "type": "string"
            }
        }
    )

    registry.register(
        "get_current_date",
        "Gets today's date",
        lambda: "2026-11-02"
    )

    return ToolPromptBuilder(registry)


def test_initialization(builder):

    assert builder is not None


def test_build_tool_description(builder):

    description = builder.build_tool_description()

    assert "calculator" in description
    assert "get_current_date" in description


def test_build_system_prompt(builder):

    prompt = builder.build_system_prompt()

    assert "IRIS" in prompt
    assert "AVAILABLE TOOLS" in prompt
    assert "calculator" in prompt


def test_prompt_contains_json_format(builder):

    prompt = builder.build_system_prompt()

    assert '"tool"' in prompt
    assert '"arguments"' in prompt


def test_prompt_contains_confirmation_rule(builder):

    prompt = builder.build_system_prompt()

    assert "confirmation" in prompt.lower()


def test_build_user_prompt(builder):

    result = builder.build_user_prompt(
        "Calculate 10 + 20"
    )

    assert "Calculate 10 + 20" in result


def test_empty_user_prompt(builder):

    with pytest.raises(ValueError):
        builder.build_user_prompt("")


def test_empty_registry():

    registry = ToolRegistry()

    builder = ToolPromptBuilder(registry)

    assert builder.build_tool_description() == (
        "No tools are currently available."
    )
