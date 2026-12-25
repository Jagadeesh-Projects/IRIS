
import pytest
import json

from iris.tools.tool_registry import ToolRegistry
from iris.tools.tool_call_parser import (
    ToolCallParser,
    ToolCallParserError
)


@pytest.fixture
def parser():

    registry = ToolRegistry()

    registry.register(
        "calculator",
        "Performs calculations",
        lambda expression: expression
    )

    registry.register(
        "get_current_date",
        "Gets today's date",
        lambda: "2026-11-02"
    )

    return ToolCallParser(registry)


def test_parse_valid_tool_call(parser):

    response = json.dumps({
        "tool": "calculator",
        "arguments": {
            "expression": "25 * 4"
        }
    })

    result = parser.parse(response)

    assert result.tool_name == "calculator"
    assert result.arguments["expression"] == "25 * 4"


def test_parse_no_tool(parser):

    response = '{"tool": "none", "arguments": {}}'

    assert parser.parse(response) is None


def test_parse_empty_response(parser):

    with pytest.raises(ToolCallParserError):
        parser.parse("")


def test_parse_invalid_json(parser):

    with pytest.raises(ToolCallParserError):
        parser.parse("{invalid json}")


def test_parse_unknown_tool(parser):

    response = '{"tool": "unknown", "arguments": {}}'

    with pytest.raises(ToolCallParserError):
        parser.parse(response)


def test_parse_invalid_arguments(parser):

    response = '{"tool": "calculator", "arguments": "invalid"}'

    with pytest.raises(ToolCallParserError):
        parser.parse(response)


def test_parse_missing_tool_name(parser):

    response = '{"arguments": {}}'

    with pytest.raises(ToolCallParserError):
        parser.parse(response)


def test_parse_markdown_json(parser):

    response = '''```json
    {
        "tool": "calculator",
        "arguments": {
            "expression": "10 + 20"
        }
    }
    ```'''

    result = parser.parse(response)

    assert result.tool_name == "calculator"


def test_parse_non_string(parser):

    with pytest.raises(ToolCallParserError):
        parser.parse(None)
