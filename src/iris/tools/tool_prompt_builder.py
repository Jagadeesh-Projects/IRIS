
import json
import logging

from iris.tools.tool_registry import ToolRegistry


logger = logging.getLogger(__name__)


class ToolPromptBuilder:

    def __init__(self, registry: ToolRegistry):

        if registry is None:
            raise ValueError("Tool Registry is required.")

        self.registry = registry

        logger.info("Tool Prompt Builder initialized.")

    def build_tool_description(self):

        tools = self.registry.list_tools()

        if not tools:
            return "No tools are currently available."

        descriptions = []

        for tool in tools:

            description = {
                "name": tool["name"],
                "description": tool["description"],
                "parameters": tool["parameters"],
                "requires_confirmation": tool[
                    "requires_confirmation"
                ]
            }

            descriptions.append(description)

        return json.dumps(
            descriptions,
            indent=2,
            ensure_ascii=False
        )

    def build_system_prompt(self):

        tool_description = self.build_tool_description()

        return f"""
You are IRIS, an intelligent personal desktop assistant.

You can answer normal questions or request tools when necessary.

AVAILABLE TOOLS:

{tool_description}

IMPORTANT RULES:

1. Use a tool only when the user's request requires it.
2. Never invent tool names.
3. Never invent tool arguments.
4. Use only tools listed above.
5. Do not execute tools yourself.
6. Requests requiring confirmation must be approved
   by the permission system before execution.
7. If no tool is needed, return a normal conversational answer.

TOOL REQUEST FORMAT:

When a tool is required, return ONLY valid JSON:

{{
    "tool": "tool_name",
    "arguments": {{
        "parameter_name": "parameter_value"
    }}
}}

When no tool is required, return:

{{
    "tool": "none",
    "arguments": {{}},
    "response": "Your normal response here."
}}

Do not include Markdown code fences around JSON.
"""

    def build_user_prompt(self, user_input: str):

        if not isinstance(user_input, str) or not user_input.strip():
            raise ValueError("User input cannot be empty.")

        return f"USER REQUEST:\n{user_input.strip()}"
