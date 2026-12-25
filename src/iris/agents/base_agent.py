
from abc import ABC, abstractmethod
import logging
from typing import Any


class BaseAgent(ABC):

    def __init__(
        self,
        name: str,
        description: str
    ):
        if not name or not name.strip():
            raise ValueError("Agent name cannot be empty.")

        if not description or not description.strip():
            raise ValueError("Agent description cannot be empty.")

        self.name = name.strip()
        self.description = description.strip()

        self.logger = logging.getLogger(
            f"iris.agents.{self.name.lower().replace(' ', '_')}"
        )

        self.logger.info(
            "%s initialized successfully.",
            self.name
        )

    @abstractmethod
    def execute(
        self,
        user_input: str,
        context: dict[str, Any] | None = None
    ) -> Any:
        """
        Execute the agent's assigned task.

        Every agent must implement this method.
        """
        raise NotImplementedError

    def get_info(self) -> dict[str, str]:
        """
        Return basic information about the agent.
        """
        return {
            "name": self.name,
            "description": self.description
        }
