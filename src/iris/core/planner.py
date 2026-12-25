
import logging
from typing import Any

logger = logging.getLogger(__name__)


class Planner:

    def __init__(self):

        self.last_plan: list[dict[str, Any]] = []

        logger.info("Planner initialized.")

    def create_plan(self, user_input: str) -> list[dict[str, Any]]:

        if not isinstance(user_input, str) or not user_input.strip():
            raise ValueError("User input cannot be empty.")

        plan = [
            {
                "step": 1,
                "description": user_input.strip(),
                "status": "pending"
            }
        ]

        self.last_plan = plan

        logger.info("Plan created with %d step(s).", len(plan))

        return [task.copy() for task in plan]

    def add_step(self, description: str) -> None:

        if not isinstance(description, str) or not description.strip():
            raise ValueError("Step description cannot be empty.")

        step = {
            "step": len(self.last_plan) + 1,
            "description": description.strip(),
            "status": "pending"
        }

        self.last_plan.append(step)

        logger.info("Planning step added: %s", description)

    def update_step_status(self, step_number: int, status: str) -> None:

        valid_statuses = ("pending", "in_progress", "completed", "failed")

        if status not in valid_statuses:
            raise ValueError("Invalid step status.")

        for step in self.last_plan:
            if step["step"] == step_number:
                step["status"] = status
                return

        raise ValueError(f"Step {step_number} does not exist.")

    def get_plan(self) -> list[dict[str, Any]]:

        return [step.copy() for step in self.last_plan]

    def clear_plan(self) -> None:

        self.last_plan.clear()

        logger.info("Plan cleared.")
