
import logging
from typing import Any

from iris.tools.tool_registry import (
    ToolRegistry,
    ToolNotFoundError
)


logger = logging.getLogger(__name__)


class ToolExecutionError(Exception):
    """Raised when tool execution fails."""


class ToolConfirmationRequiredError(ToolExecutionError):
    """Raised when a tool requires user confirmation."""


class ToolExecutor:

    def __init__(self, registry: ToolRegistry):

        if registry is None:
            raise ValueError("Tool registry is required.")

        self.registry = registry

        logger.info("Tool Executor initialized.")

    def execute(
        self,
        tool_name: str,
        arguments: dict[str, Any] | None = None,
        confirmed: bool = False
    ) -> Any:

        try:
            tool = self.registry.get_tool(tool_name)

            if tool.requires_confirmation and not confirmed:
                raise ToolConfirmationRequiredError(
                    f"Tool '{tool_name}' requires user confirmation."
                )

            if arguments is None:
                arguments = {}

            if not isinstance(arguments, dict):
                raise ToolExecutionError(
                    "Tool arguments must be a dictionary."
                )

            logger.info("Executing tool: %s", tool_name)

            result = tool.function(**arguments)

            logger.info("Tool executed successfully: %s", tool_name)

            return result

        except ToolNotFoundError:
            raise

        except ToolExecutionError:
            raise

        except Exception as error:

            logger.exception(
                "Tool execution failed: %s",
                tool_name
            )

            raise ToolExecutionError(
                f"Execution of '{tool_name}' failed: {error}"
            ) from error
