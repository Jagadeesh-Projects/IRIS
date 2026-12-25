
from dataclasses import dataclass, field
from typing import Any, Callable

import logging


logger = logging.getLogger(__name__)


class ToolRegistryError(Exception):
    """Base exception for tool registry errors."""


class ToolAlreadyExistsError(ToolRegistryError):
    """Raised when a tool is already registered."""


class ToolNotFoundError(ToolRegistryError):
    """Raised when a requested tool does not exist."""


@dataclass
class ToolDefinition:
    name: str
    description: str
    function: Callable
    parameters: dict[str, Any] = field(default_factory=dict)
    requires_confirmation: bool = False

    def __post_init__(self):

        if not self.name.strip():
            raise ValueError("Tool name cannot be empty.")

        if not self.description.strip():
            raise ValueError("Tool description cannot be empty.")

        if not callable(self.function):
            raise ValueError("Tool function must be callable.")


class ToolRegistry:

    def __init__(self):

        self._tools: dict[str, ToolDefinition] = {}

        logger.info("Tool Registry initialized.")

    def register(
        self,
        name: str,
        description: str,
        function: Callable,
        parameters: dict | None = None,
        requires_confirmation: bool = False
    ):

        name = name.strip()

        if name in self._tools:
            raise ToolAlreadyExistsError(
                f"Tool '{name}' is already registered."
            )

        tool = ToolDefinition(
            name=name,
            description=description,
            function=function,
            parameters=parameters or {},
            requires_confirmation=requires_confirmation
        )

        self._tools[name] = tool

        logger.info("Tool registered: %s", name)

        return tool

    def unregister(self, name: str):

        if name not in self._tools:
            raise ToolNotFoundError(
                f"Tool '{name}' was not found."
            )

        del self._tools[name]

        logger.info("Tool unregistered: %s", name)

    def get_tool(self, name: str) -> ToolDefinition:

        tool = self._tools.get(name)

        if tool is None:
            raise ToolNotFoundError(
                f"Tool '{name}' was not found."
            )

        return tool

    def list_tools(self) -> list[dict]:

        return [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters,
                "requires_confirmation": tool.requires_confirmation
            }
            for tool in self._tools.values()
        ]

    def has_tool(self, name: str) -> bool:

        return name in self._tools

    def count(self) -> int:

        return len(self._tools)

    def clear(self):

        self._tools.clear()

        logger.info("Tool Registry cleared.")
