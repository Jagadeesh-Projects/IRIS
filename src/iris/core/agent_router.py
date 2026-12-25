
import logging
from typing import Any

logger = logging.getLogger(__name__)


class AgentRouter:

    def __init__(self):

        self.agents: dict[str, Any] = {}

        logger.info("Agent Router initialized.")

    def register_agent(self, name: str, agent: Any) -> None:

        if not name or not name.strip():
            raise ValueError("Agent name cannot be empty.")

        if agent is None:
            raise ValueError("Agent cannot be None.")

        key = name.strip().lower()

        if key in self.agents:
            raise ValueError(f"Agent '{key}' is already registered.")

        self.agents[key] = agent

        logger.info("Agent registered: %s", key)

    def unregister_agent(self, name: str) -> None:

        key = name.strip().lower()

        if key not in self.agents:
            raise ValueError(f"Agent '{key}' is not registered.")

        del self.agents[key]

        logger.info("Agent unregistered: %s", key)

    def get_agent(self, name: str) -> Any:

        key = name.strip().lower()

        agent = self.agents.get(key)

        if agent is None:
            raise ValueError(f"Agent '{key}' is not registered.")

        return agent

    def get_registered_agents(self) -> list[str]:

        return list(self.agents.keys())

    def route(self, agent_name: str, user_input: str, context=None):

        if not isinstance(user_input, str) or not user_input.strip():
            raise ValueError("User input cannot be empty.")

        agent = self.get_agent(agent_name)

        logger.info(
            "Routing request to agent: %s",
            agent_name
        )

        return agent.execute(
            user_input=user_input,
            context=context
        )
