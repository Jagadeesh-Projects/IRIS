import logging
from typing import Any

from iris.memory.chat_history import ChatHistory

logger = logging.getLogger(__name__)


class ConversationManager:

    def __init__(
        self,
        chat_history: ChatHistory | None = None
    ):

        self.chat_history = chat_history or ChatHistory()

        self.active_conversation_id = None

        self._restore_last_conversation()

        logger.info("Conversation Manager initialized.")

    def _get_latest_conversation(self, conversations):
        """Return the most recently created conversation by its ID."""
        if not conversations:
            return None

        return max(
            conversations,
            key=lambda conversation: int(conversation["id"])
        )

    def _restore_last_conversation(self):

        conversations = self.chat_history.get_all_conversations()
        latest_conversation = self._get_latest_conversation(conversations)

        if latest_conversation is not None:
            self.active_conversation_id = latest_conversation["id"]

            logger.info(
                "Restored latest conversation: %s",
                self.active_conversation_id
            )

    def create_conversation(
        self,
        title: str = "New Chat"
    ) -> dict[str, Any]:

        conversation = self.chat_history.create_conversation(title)

        self.active_conversation_id = conversation["id"]

        logger.info(
            "Active conversation created: %s",
            self.active_conversation_id
        )

        return conversation

    def get_active_conversation(self):

        if self.active_conversation_id is None:
            return None

        return self.chat_history.get_conversation(
            self.active_conversation_id
        )

    def switch_conversation(
        self,
        conversation_id: int
    ) -> list[dict[str, Any]]:

        conversation = self.chat_history.get_conversation(
            conversation_id
        )

        if conversation is None:
            raise ValueError("Conversation does not exist.")

        self.active_conversation_id = conversation_id

        logger.info(
            "Switched to conversation: %s",
            conversation_id
        )

        return self.chat_history.get_messages(conversation_id)

    def save_message(
        self,
        role: str,
        content: str
    ) -> dict[str, Any]:

        if self.active_conversation_id is None:
            self.create_conversation()

        message = self.chat_history.add_message(
            self.active_conversation_id,
            role,
            content
        )

        # Automatically title the conversation
        # using its first user message.
        if role == "user":

            conversation = self.get_active_conversation()

            if conversation and conversation["title"] == "New Chat":

                user_messages = [
                    item for item in self.get_messages()
                    if item["role"] == "user"
                ]

                if len(user_messages) == 1:

                    title = content.strip().replace("\\n", " ")

                    if len(title) > 40:
                        title = title[:37] + "..."

                    self.rename_conversation(title)

        return message

    def get_messages(self) -> list[dict[str, Any]]:

        if self.active_conversation_id is None:
            return []

        return self.chat_history.get_messages(
            self.active_conversation_id
        )

    def get_all_conversations(self) -> list[dict[str, Any]]:

        return self.chat_history.get_all_conversations()

    def rename_conversation(
        self,
        new_title: str,
        conversation_id: int | None = None
    ) -> bool:

        target_id = (
            conversation_id
            if conversation_id is not None
            else self.active_conversation_id
        )

        if target_id is None:
            raise ValueError("No active conversation selected.")

        return self.chat_history.rename_conversation(
            target_id,
            new_title
        )

    def delete_conversation(
        self,
        conversation_id: int | None = None
    ) -> bool:

        target_id = (
            conversation_id
            if conversation_id is not None
            else self.active_conversation_id
        )

        if target_id is None:
            return False

        deleted = self.chat_history.delete_conversation(target_id)

        if deleted and target_id == self.active_conversation_id:

            self.active_conversation_id = None

            conversations = self.get_all_conversations()
            latest_conversation = self._get_latest_conversation(
                conversations
            )

            if latest_conversation is not None:
                self.active_conversation_id = latest_conversation["id"]

        return deleted

    def search_chats(
        self,
        query: str
    ) -> list[dict[str, Any]]:

        return self.chat_history.search_chats(query)

    def clear_active_conversation(self) -> bool:

        if self.active_conversation_id is None:
            return False

        return self.delete_conversation(
            self.active_conversation_id
        )

    def get_conversation_count(self) -> int:

        return self.chat_history.conversation_count()
