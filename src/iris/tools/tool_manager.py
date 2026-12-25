
import logging
from typing import Any, Callable

from iris.tools.tool_registry import ToolRegistry
from iris.tools.tool_executor import (
    ToolExecutor,
    ToolConfirmationRequiredError
)
from iris.tools.permission_manager import PermissionManager


logger = logging.getLogger(__name__)


class ToolManager:

    def __init__(self):

        self.registry = ToolRegistry()

        self.permission_manager = PermissionManager(
            self.registry
        )

        self.executor = ToolExecutor(
            self.registry
        )

        logger.info("Tool Manager initialized.")

    def register_tool(
        self,
        name: str,
        description: str,
        function: Callable,
        parameters: dict | None = None,
        requires_confirmation: bool = False
    ):

        return self.registry.register(
            name=name,
            description=description,
            function=function,
            parameters=parameters,
            requires_confirmation=requires_confirmation
        )

    def execute_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any] | None = None,
        confirmed: bool = False
    ):

        if not self.permission_manager.is_allowed(tool_name):
            raise ValueError(
                f"Tool '{tool_name}' is not allowed."
            )

        requires_confirmation = (
            self.permission_manager.requires_confirmation(
                tool_name
            )
        )

        if requires_confirmation and not confirmed:
            raise ToolConfirmationRequiredError(
                f"Confirmation required for '{tool_name}'."
            )

        result = self.executor.execute(
            tool_name=tool_name,
            arguments=arguments,
            confirmed=True
        )

        logger.info("Tool Manager executed: %s", tool_name)

        return result

    def list_tools(self):

        return self.registry.list_tools()

    def get_tool(self, tool_name: str):

        return self.registry.get_tool(tool_name)

    def set_permission(
        self,
        tool_name: str,
        requires_confirmation: bool
    ):

        self.permission_manager.set_permission(
            tool_name,
            requires_confirmation
        )

    def unregister_tool(self, tool_name: str):

        self.permission_manager.reset_permission(tool_name)
        self.registry.unregister(tool_name)

    def clear(self):

        self.registry.clear()
        self.permission_manager.reset_all()
