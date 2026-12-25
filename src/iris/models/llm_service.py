
import logging

from iris.models.model_manager import ModelManager
from iris.models.prompt_manager import PromptManager


logger = logging.getLogger(__name__)


class LLMService:

    def __init__(
        self,
        model_manager=None,
        prompt_manager=None
    ):

        self.model_manager = (
            model_manager or ModelManager()
        )

        self.prompt_manager = (
            prompt_manager or PromptManager()
        )

        self.conversation_history = []

        logger.info("LLM Service initialized")

    def chat(self, user_input: str) -> str:

        if not user_input or not user_input.strip():
            raise ValueError("User input cannot be empty.")

        messages = self.prompt_manager.build_messages(
            user_input=user_input,
            history=self.conversation_history
        )

        response = self.model_manager.generate_chat(
            messages
        )

        self.conversation_history.extend([
            {
                "role": "user",
                "content": user_input.strip()
            },
            {
                "role": "assistant",
                "content": response
            }
        ])

        max_messages = self.prompt_manager.max_history

        self.conversation_history = (
            self.conversation_history[-max_messages:]
        )

        logger.info("Conversation response generated")

        return response

    def clear_history(self):

        self.conversation_history.clear()

        logger.info("Conversation history cleared")

    def get_history(self) -> list[dict]:

        return [
            message.copy()
            for message in self.conversation_history
        ]
