
import logging
from datetime import datetime, timezone
from typing import Any

from iris.agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)


class TaskAgent(BaseAgent):

    def __init__(self):

        super().__init__(
            name="Task Agent",
            description="Creates, manages and tracks user tasks."
        )

        self.tasks: list[dict[str, Any]] = []
        self.next_id = 1

        logger.info("Task Agent initialized.")

    def add_task(self, title: str) -> dict[str, Any]:

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Task title cannot be empty.")

        task = {
            "id": self.next_id,
            "title": title.strip(),
            "status": "pending",
            "created_at": datetime.now(timezone.utc).isoformat()
        }

        self.tasks.append(task)
        self.next_id += 1

        logger.info("Task created: %s", task["title"])

        return task.copy()

    def get_tasks(self) -> list[dict[str, Any]]:

        return [task.copy() for task in self.tasks]

    def complete_task(self, task_id: int) -> bool:

        for task in self.tasks:

            if task["id"] == task_id:

                task["status"] = "completed"

                logger.info("Task completed: %s", task_id)

                return True

        return False

    def delete_task(self, task_id: int) -> bool:

        for index, task in enumerate(self.tasks):

            if task["id"] == task_id:

                self.tasks.pop(index)

                logger.info("Task deleted: %s", task_id)

                return True

        return False

    def execute(
        self,
        user_input: str,
        context: dict[str, Any] | None = None
    ) -> str:

        if not isinstance(user_input, str) or not user_input.strip():
            raise ValueError("Task request cannot be empty.")

        command = user_input.strip()
        normalized = command.lower()

        # ADD TASK
        if normalized.startswith(("add task", "create task")):

            title = command.split(":", 1)[1].strip() if ":" in command else ""

            if not title:
                prefix = (
                    "add task" if normalized.startswith("add task")
                    else "create task"
                )
                title = command[len(prefix):].strip()

            if not title:
                return "What task would you like me to add?"

            task = self.add_task(title)

            return f"Task {task['id']} created: {task['title']}"

        # LIST TASKS
        if normalized in ("show tasks", "list tasks", "my tasks"):

            if not self.tasks:
                return "You don't have any tasks yet."

            lines = ["Here are your tasks:"]

            for task in self.tasks:
                lines.append(
                    f"{task['id']}. {task['title']} "
                    f"[{task['status']}]"
                )

            return "\n".join(lines)

        # COMPLETE TASK
        if normalized.startswith("complete task"):

            task_id_text = command[len("complete task"):].strip()

            if not task_id_text.isdigit():
                return "Please provide a valid task ID."

            task_id = int(task_id_text)

            if self.complete_task(task_id):
                return f"Task {task_id} marked as completed."

            return f"Task {task_id} was not found."

        # DELETE TASK
        if normalized.startswith("delete task"):

            task_id_text = command[len("delete task"):].strip()

            if not task_id_text.isdigit():
                return "Please provide a valid task ID."

            task_id = int(task_id_text)

            if self.delete_task(task_id):
                return f"Task {task_id} deleted successfully."

            return f"Task {task_id} was not found."

        return (
            "I can help you manage tasks. Try: "
            "'Add task: Complete IRIS', 'Show tasks', "
            "'Complete task 1', or 'Delete task 1'."
        )
