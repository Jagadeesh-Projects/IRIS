
import json
import logging

from iris.tools.tool_manager import ToolManager
from iris.tools.tool_call_parser import (
    ToolCallParser,
    ToolCallParserError
)
from iris.tools.tool_prompt_builder import ToolPromptBuilder


logger = logging.getLogger(__name__)


class ToolCallingEngineError(Exception):
    """Base exception for tool calling engine errors."""


class ToolCallingEngine:

    def __init__(self, llm_service, tool_manager: ToolManager):

        if llm_service is None:
            raise ValueError("LLM Service is required.")

        if tool_manager is None:
            raise ValueError("Tool Manager is required.")

        self.llm_service = llm_service
        self.tool_manager = tool_manager

        self.prompt_builder = ToolPromptBuilder(
            tool_manager.registry
        )

        self.parser = ToolCallParser(
            tool_manager.registry
        )

        self.pending_tool_call = None

        logger.info("Tool Calling Engine initialized.")

    def process_request(self, user_input: str):

        if not isinstance(user_input, str) or not user_input.strip():
            raise ValueError("User input cannot be empty.")

        if self.pending_tool_call is not None:
            raise ToolCallingEngineError(
                "A tool is awaiting approval. Approve or reject it first."
            )

        system_prompt = self.prompt_builder.build_system_prompt()
        user_prompt = self.prompt_builder.build_user_prompt(user_input)

        combined_prompt = (
            system_prompt
            + "\n\n"
            + user_prompt
        )

        try:
            response = self.llm_service.chat(combined_prompt)

        except Exception as error:
            logger.exception("LLM request failed.")

            raise ToolCallingEngineError(
                f"Could not get a response from the LLM: {error}"
            ) from error

        try:
            tool_call = self.parser.parse(response)

        except ToolCallParserError:
            # If Qwen returns an ordinary conversational answer,
            # preserve it instead of trying to execute anything.
            logger.warning(
                "LLM returned a response that was not a valid tool call."
            )

            return {
                "status": "completed",
                "tool_used": False,
                "response": response
            }

        if tool_call is None:

            try:
                data = json.loads(response)
                normal_response = data.get(
                    "response",
                    "How can I help you?"
                )

            except (json.JSONDecodeError, AttributeError):
                normal_response = response

            return {
                "status": "completed",
                "tool_used": False,
                "response": normal_response
            }

        requires_confirmation = (
            self.tool_manager.permission_manager.requires_confirmation(
                tool_call.tool_name
            )
        )

        if requires_confirmation:

            self.pending_tool_call = tool_call

            logger.info(
                "Tool awaiting confirmation: %s",
                tool_call.tool_name
            )

            return {
                "status": "confirmation_required",
                "tool_used": False,
                "tool": tool_call.tool_name,
                "arguments": tool_call.arguments,
                "message": (
                    f"IRIS wants to use '{tool_call.tool_name}'. "
                    "User approval is required."
                )
            }

        try:

            result = self.tool_manager.execute_tool(
                tool_call.tool_name,
                tool_call.arguments
            )

            return {
                "status": "completed",
                "tool_used": True,
                "tool": tool_call.tool_name,
                "result": result
            }

        except Exception as error:

            logger.exception("Tool execution failed.")

            raise ToolCallingEngineError(
                f"Tool execution failed: {error}"
            ) from error

    def approve_pending_tool(self, approved: bool):

        if self.pending_tool_call is None:
            raise ToolCallingEngineError(
                "There is no pending tool awaiting approval."
            )

        if not isinstance(approved, bool):
            raise ValueError("Approval must be True or False.")

        tool_call = self.pending_tool_call

        # Clear the pending call before execution.
        self.pending_tool_call = None

        if not approved:

            logger.info(
                "User rejected tool: %s",
                tool_call.tool_name
            )

            return {
                "status": "rejected",
                "tool_used": False,
                "tool": tool_call.tool_name,
                "message": "Tool execution was rejected."
            }

        try:

            result = self.tool_manager.execute_tool(
                tool_call.tool_name,
                tool_call.arguments,
                confirmed=True
            )

            logger.info(
                "Approved tool executed: %s",
                tool_call.tool_name
            )

            return {
                "status": "completed",
                "tool_used": True,
                "tool": tool_call.tool_name,
                "result": result
            }

        except Exception as error:

            logger.exception("Approved tool execution failed.")

            raise ToolCallingEngineError(
                f"Approved tool execution failed: {error}"
            ) from error
