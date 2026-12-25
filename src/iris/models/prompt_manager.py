
import logging


logger = logging.getLogger(__name__)


class PromptManager:

    def __init__(self, max_history: int = 10):

        self.max_history = max_history

        self.system_prompt = """
You are IRIS, an advanced personal desktop AI assistant.

Your responsibilities:

1. Understand the user's requests.
2. Provide accurate and helpful answers.
3. Explain technical concepts clearly.
4. Maintain natural conversations.
5. Use available conversation history when relevant.
6. Never claim to have performed an action unless
   it was actually executed and confirmed.
7. Ask for clarification when necessary.
8. Respect user privacy and system permissions.

You operate locally through the Ollama runtime.

Your goal is to assist the user intelligently,
efficiently, and reliably.
"""

        logger.info("Prompt Manager initialized")

    def set_system_prompt(self, prompt: str):

        if not prompt or not prompt.strip():
            raise ValueError("System prompt cannot be empty.")

        self.system_prompt = prompt.strip()

        logger.info("System prompt updated")

    def get_system_prompt(self) -> str:

        return self.system_prompt

    def build_messages(
        self,
        user_input: str,
        history: list[dict] | None = None
    ) -> list[dict]:

        if not user_input or not user_input.strip():
            raise ValueError("User input cannot be empty.")

        messages = [
            {
                "role": "system",
                "content": self.system_prompt.strip()
            }
        ]

        if history:

            valid_history = []

            for message in history:

                if not isinstance(message, dict):
                    raise ValueError("Invalid history message.")

                role = message.get("role")
                content = message.get("content")

                if role not in ("user", "assistant"):
                    raise ValueError("Invalid history role.")

                if not isinstance(content, str) or not content.strip():
                    raise ValueError("Invalid history content.")

                valid_history.append({
                    "role": role,
                    "content": content.strip()
                })

            messages.extend(
                valid_history[-self.max_history:]
            )

        messages.append({
            "role": "user",
            "content": user_input.strip()
        })

        logger.debug(
            "Prepared %d messages",
            len(messages)
        )

        return messages
