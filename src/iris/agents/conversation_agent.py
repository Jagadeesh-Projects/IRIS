
import logging

from iris.agents.base_agent import BaseAgent
from iris.models.llm_service import LLMService

logger = logging.getLogger(__name__)


class ConversationAgent(BaseAgent):

    def __init__(self, llm_service=None):

        super().__init__(
            name="Conversation Agent",
            description="Handles general conversations and questions using the LLM."
        )

        self.llm_service = llm_service or LLMService()

        logger.info("Conversation Agent initialized.")

    def execute(self, user_input: str, context=None) -> str:

        if not isinstance(user_input, str) or not user_input.strip():
            raise ValueError("User input cannot be empty.")

        logger.info("Processing conversation request.")

        try:
            response = self.llm_service.chat(user_input.strip())

            if not isinstance(response, str) or not response.strip():
                raise RuntimeError("LLM returned an empty response.")

            return response.strip()

        except Exception:
            logger.exception("Conversation Agent failed.")
            raise
