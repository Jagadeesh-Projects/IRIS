
import json
import logging
from typing import Any

from iris.core.context_engine import ContextEngine
from iris.core.agent_router import AgentRouter
from iris.core.planner import Planner
from iris.core.event_bus import EventBus
from iris.core.intent_classifier import IntentClassifier

from iris.models.llm_service import LLMService

from iris.agents.conversation_agent import ConversationAgent
from iris.agents.memory_agent import MemoryAgent
from iris.agents.research_agent import ResearchAgent
from iris.agents.task_agent import TaskAgent
from iris.agents.system_agent import SystemAgent

from iris.tools.tool_manager import ToolManager
from iris.tools.default_tools import DefaultTools
from iris.tools.tool_calling_engine import ToolCallingEngine

from iris.memory.conversation_manager import ConversationManager


logger = logging.getLogger(__name__)


class Orchestrator:

    def __init__(
        self,
        llm_service=None,
        context_engine=None,
        agent_router=None,
        planner=None,
        event_bus=None,
        intent_classifier=None,
        register_default_agents=True,
        tool_manager=None,
        tool_calling_engine=None,
        enable_tool_calling=True,
        conversation_manager=None,
        enable_chat_history=True
    ):

        self.llm_service = llm_service or LLMService()
        self.context_engine = context_engine or ContextEngine()
        self.agent_router = agent_router or AgentRouter()
        self.planner = planner or Planner()
        self.event_bus = event_bus or EventBus()
        self.intent_classifier = intent_classifier or IntentClassifier()

        self.tool_manager = tool_manager
        self.tool_calling_engine = tool_calling_engine

        self.enable_tool_calling = enable_tool_calling
        self.enable_chat_history = enable_chat_history

        self.conversation_manager = None

        # Tool initialization
        if self.enable_tool_calling:

            if self.tool_manager is None:

                self.tool_manager = ToolManager()

                self.default_tools = DefaultTools(
                    self.tool_manager
                )

            else:
                self.default_tools = None

            if self.tool_calling_engine is None:

                self.tool_calling_engine = ToolCallingEngine(
                    self.llm_service,
                    self.tool_manager
                )

        # Persistent chat history initialization
        if self.enable_chat_history:

            self.conversation_manager = (
                conversation_manager or ConversationManager()
            )

            if self.conversation_manager.active_conversation_id is None:
                self.conversation_manager.create_conversation()

            self._load_active_conversation()

        if register_default_agents:
            self.register_default_agents()

        logger.info("IRIS Orchestrator initialized.")

    # ---------------------------------------------------------
    # AGENT MANAGEMENT
    # ---------------------------------------------------------

    def register_default_agents(self):

        agents = {
            "conversation": ConversationAgent(self.llm_service),
            "memory": MemoryAgent(),
            "research": ResearchAgent(self.llm_service),
            "task": TaskAgent(),
            "system": SystemAgent()
        }

        for name, agent in agents.items():

            if name not in self.agent_router.get_registered_agents():

                self.agent_router.register_agent(
                    name,
                    agent
                )

        logger.info("Default IRIS agents registered.")

    def get_available_agents(self) -> list[str]:

        return self.agent_router.get_registered_agents()

    def get_available_tools(self) -> list[dict]:

        if self.tool_manager is None:
            return []

        return self.tool_manager.list_tools()

    # ---------------------------------------------------------
    # CHAT HISTORY SYNCHRONIZATION
    # ---------------------------------------------------------

    def _sync_history(self, messages):

        # Synchronize ContextEngine
        self.context_engine.clear_history()

        for message in messages:
            self.context_engine.add_message(
                message["role"],
                message["content"]
            )

        # Synchronize LLMService
        if hasattr(self.llm_service, "clear_history"):
            self.llm_service.clear_history()

        max_messages = getattr(
            getattr(self.llm_service, "prompt_manager", None),
            "max_history",
            len(messages)
        )

        if not isinstance(max_messages, int) or max_messages < 1:
            max_messages = len(messages)

        self.llm_service.conversation_history = [
            {
                "role": message["role"],
                "content": message["content"]
            }
            for message in messages[-max_messages:]
        ]

    def _load_active_conversation(self):

        if not self.enable_chat_history:
            return

        messages = self.conversation_manager.get_messages()

        self._sync_history(messages)

        logger.info(
            "Loaded conversation: %s",
            self.conversation_manager.active_conversation_id
        )

    # ---------------------------------------------------------
    # CONVERSATION MANAGEMENT
    # ---------------------------------------------------------

    def create_conversation(
        self,
        title: str = "New Chat"
    ) -> dict[str, Any]:

        if not self.enable_chat_history:
            raise RuntimeError("Chat history is disabled.")

        conversation = (
            self.conversation_manager.create_conversation(title)
        )

        self._sync_history([])

        self.event_bus.publish(
            "conversation_created",
            conversation
        )

        return conversation

    def get_active_conversation(self):

        if not self.enable_chat_history:
            return None

        return self.conversation_manager.get_active_conversation()

    def get_all_conversations(self) -> list[dict[str, Any]]:

        if not self.enable_chat_history:
            return []

        return self.conversation_manager.get_all_conversations()

    def switch_conversation(
        self,
        conversation_id: int
    ) -> list[dict[str, Any]]:

        if not self.enable_chat_history:
            raise RuntimeError("Chat history is disabled.")

        messages = self.conversation_manager.switch_conversation(
            conversation_id
        )

        self._sync_history(messages)

        self.event_bus.publish(
            "conversation_switched",
            {
                "conversation_id": conversation_id
            }
        )

        return messages

    def rename_conversation(
        self,
        new_title: str,
        conversation_id: int | None = None
    ) -> bool:

        if not self.enable_chat_history:
            raise RuntimeError("Chat history is disabled.")

        return self.conversation_manager.rename_conversation(
            new_title,
            conversation_id
        )

    def delete_conversation(
        self,
        conversation_id: int | None = None
    ) -> bool:

        if not self.enable_chat_history:
            raise RuntimeError("Chat history is disabled.")

        deleted = self.conversation_manager.delete_conversation(
            conversation_id
        )

        if deleted:
            self._load_active_conversation()

            self.event_bus.publish(
                "conversation_deleted",
                {
                    "conversation_id": conversation_id
                }
            )

        return deleted

    def search_chats(
        self,
        query: str
    ) -> list[dict[str, Any]]:

        if not self.enable_chat_history:
            return []

        return self.conversation_manager.search_chats(query)

    # ---------------------------------------------------------
    # TOOL RESULT FORMATTING
    # ---------------------------------------------------------

    def _format_tool_result(self, result: dict) -> str:

        status = result.get("status")

        if status == "confirmation_required":

            return result.get(
                "message",
                "This action requires your confirmation."
            )

        if status == "rejected":

            return result.get(
                "message",
                "Tool execution was rejected."
            )

        if result.get("tool_used"):

            tool_name = result.get("tool", "tool")
            tool_result = result.get("result")

            if isinstance(tool_result, (dict, list)):

                formatted_result = json.dumps(
                    tool_result,
                    indent=2,
                    ensure_ascii=False
                )

            else:
                formatted_result = str(tool_result)

            return (
                f"Tool executed successfully: {tool_name}\n"
                f"{formatted_result}"
            )

        return str(
            result.get("response", "How can I help you?")
        )

    # ---------------------------------------------------------
    # REQUEST PROCESSING
    # ---------------------------------------------------------

    def process_request(
        self,
        user_input: str,
        agent_name: str | None = None,
        additional_context: dict[str, Any] | None = None
    ) -> str:

        if not isinstance(user_input, str) or not user_input.strip():
            raise ValueError("User input cannot be empty.")

        user_input = user_input.strip()

        context = self.context_engine.build_context(
            user_input=user_input,
            additional_context=additional_context
        )

        # Ensure request-specific fields survive ContextEngine processing.
        # The active document ID must reach ResearchAgent for RAG retrieval.
        if not isinstance(context, dict):
            context = {}

        if isinstance(additional_context, dict):
            context.update(additional_context)

        rag_requested = (
            isinstance(additional_context, dict)
            and additional_context.get("use_rag") is True
            and bool(additional_context.get("document_id"))
        )

        selected_agent = (
            agent_name
            if agent_name is not None
            else self.intent_classifier.classify(user_input)
        )

        # Active-document requests bypass conversation tool calling.
        # An explicitly selected agent still takes precedence.
        if agent_name is None and rag_requested:
            selected_agent = "research"
            logger.info(
                "Active document %s detected. "
                "Routing request to Research Agent.",
                additional_context.get("document_id")
            )

        # Prioritize document-based RAG requests over normal conversation
        # and tool routing when an uploaded document is active.
        if (
            agent_name is None
            and isinstance(additional_context, dict)
            and additional_context.get("use_rag") is True
            and additional_context.get("document_id")
        ):
            selected_agent = "research"

            logger.info(
                "Active document detected. "
                "Routing request to Research Agent."
            )

        self.event_bus.publish(
            "request_started",
            {
                "user_input": user_input,
                "agent": selected_agent
            }
        )

        try:

            # Tool calling
            if (
                self.enable_tool_calling
                and selected_agent == "conversation"
            ):

                tool_result = self.tool_calling_engine.process_request(
                    user_input
                )

                response = self._format_tool_result(tool_result)

            else:

                response = self.agent_router.route(
                    agent_name=selected_agent,
                    user_input=user_input,
                    context=context
                )

            if not isinstance(response, str) or not response.strip():
                raise ValueError("The agent returned an empty response.")

            response = response.strip()

            # Update active in-memory context
            self.context_engine.add_message(
                "user",
                user_input
            )

            self.context_engine.add_message(
                "assistant",
                response
            )

            # Permanently save conversation
            if self.enable_chat_history:

                self.conversation_manager.save_message(
                    "user",
                    user_input
                )

                self.conversation_manager.save_message(
                    "assistant",
                    response
                )

            self.event_bus.publish(
                "response_generated",
                {
                    "user_input": user_input,
                    "response": response,
                    "agent": selected_agent
                }
            )

            logger.info(
                "Request processed by %s agent.",
                selected_agent
            )

            return response

        except Exception as error:

            self.event_bus.publish(
                "request_failed",
                {
                    "user_input": user_input,
                    "agent": selected_agent,
                    "error": str(error)
                }
            )

            logger.exception("Failed to process request.")

            raise

    # ---------------------------------------------------------
    # TOOL APPROVAL
    # ---------------------------------------------------------

    def approve_pending_tool(self, approved: bool) -> str:

        if not self.enable_tool_calling:
            raise RuntimeError("Tool calling is disabled.")

        result = self.tool_calling_engine.approve_pending_tool(
            approved
        )

        response = self._format_tool_result(result)

        self.context_engine.add_message(
            "assistant",
            response
        )

        if self.enable_chat_history:

            self.conversation_manager.save_message(
                "assistant",
                response
            )

        self.event_bus.publish(
            "tool_approval_processed",
            {
                "approved": approved,
                "result": result
            }
        )

        return response

    # ---------------------------------------------------------
    # PLANNER
    # ---------------------------------------------------------

    def create_plan(
        self,
        user_input: str
    ) -> list[dict[str, Any]]:

        plan = self.planner.create_plan(user_input)

        self.event_bus.publish(
            "plan_created",
            {
                "plan": plan
            }
        )

        return plan

    # ---------------------------------------------------------
    # HISTORY
    # ---------------------------------------------------------

    def get_conversation_history(self) -> list[dict[str, str]]:

        return self.context_engine.get_history()

    def clear_conversation(self) -> None:

        if self.enable_chat_history:

            # Keep the old conversation saved.
            # Start a fresh conversation instead.
            self.create_conversation()

        else:

            self.context_engine.clear_history()

            self.llm_service.clear_history()

        logger.info("New conversation started.")

        self.event_bus.publish(
            "conversation_cleared",
            None
        )
