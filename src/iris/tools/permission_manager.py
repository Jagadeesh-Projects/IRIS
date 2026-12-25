
import logging

from iris.tools.tool_registry import ToolRegistry


logger = logging.getLogger(__name__)


class PermissionManagerError(Exception):
    """Base exception for permission errors."""


class PermissionManager:

    def __init__(self, registry: ToolRegistry):

        if registry is None:
            raise ValueError("Tool registry is required.")

        self.registry = registry
        self._permissions = {}

        logger.info("Permission Manager initialized.")

    def set_permission(
        self,
        tool_name: str,
        requires_confirmation: bool
    ):

        if not self.registry.has_tool(tool_name):
            raise PermissionManagerError(
                f"Tool '{tool_name}' is not registered."
            )

        if not isinstance(requires_confirmation, bool):
            raise ValueError(
                "Permission must be a boolean value."
            )

        self._permissions[tool_name] = requires_confirmation

        logger.info(
            "Permission updated for %s: confirmation=%s",
            tool_name,
            requires_confirmation
        )

    def requires_confirmation(self, tool_name: str) -> bool:

        if not self.registry.has_tool(tool_name):
            raise PermissionManagerError(
                f"Tool '{tool_name}' is not registered."
            )

        if tool_name in self._permissions:
            return self._permissions[tool_name]

        tool = self.registry.get_tool(tool_name)

        return tool.requires_confirmation

    def is_allowed(self, tool_name: str) -> bool:

        return self.registry.has_tool(tool_name)

    def get_permission(self, tool_name: str) -> dict:

        if not self.registry.has_tool(tool_name):
            raise PermissionManagerError(
                f"Tool '{tool_name}' is not registered."
            )

        return {
            "tool_name": tool_name,
            "allowed": True,
            "requires_confirmation": self.requires_confirmation(
                tool_name
            )
        }

    def reset_permission(self, tool_name: str):

        if tool_name not in self._permissions:
            return

        del self._permissions[tool_name]

        logger.info("Permission reset for %s", tool_name)

    def reset_all(self):

        self._permissions.clear()

        logger.info("All custom permissions reset.")
