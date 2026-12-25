
import json
import logging
import re

from dataclasses import dataclass
from typing import Any

from iris.tools.tool_registry import ToolRegistry


logger = logging.getLogger(__name__)


class ToolCallParserError(Exception):
    """Raised when tool call parsing fails."""


@dataclass
class ToolCall:
    tool_name: str
    arguments: dict[str, Any]


class ToolCallParser:

    def __init__(self, registry: ToolRegistry):

        if registry is None:
            raise ValueError("Tool Registry is required.")

        self.registry = registry

        logger.info("Tool Call Parser initialized.")

    def parse(self, response: str) -> ToolCall | None:

        if not isinstance(response, str) or not response.strip():
            raise ToolCallParserError("Response cannot be empty.")

        response = response.strip()

        if response.startswith("```"):

            response = re.sub(
                r"^```(?:json)?\s*",
                "",
                response,
                flags=re.IGNORECASE
            )

            response = re.sub(r"\s*```$", "", response)

        try:
            data = json.loads(response)

        except json.JSONDecodeError as error:
            raise ToolCallParserError(
                "Invalid JSON tool call."
            ) from error

        if not isinstance(data, dict):
            raise ToolCallParserError(
                "Tool call must be a JSON object."
            )

        tool_name = data.get("tool")
        arguments = data.get("arguments", {})

        if tool_name == "none":
            return None

        if not isinstance(tool_name, str) or not tool_name.strip():
            raise ToolCallParserError(
                "A valid tool name is required."
            )

        if not isinstance(arguments, dict):
            raise ToolCallParserError(
                "Tool arguments must be a JSON object."
            )

        if not self.registry.has_tool(tool_name):
            raise ToolCallParserError(
                f"Unknown tool: {tool_name}"
            )

        tool_call = ToolCall(
            tool_name=tool_name,
            arguments=arguments
        )

        logger.info("Tool call parsed: %s", tool_name)

        return tool_call
