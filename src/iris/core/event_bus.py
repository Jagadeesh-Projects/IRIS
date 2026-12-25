
import logging
from collections import defaultdict
from typing import Any, Callable

logger = logging.getLogger(__name__)


class EventBus:

    def __init__(self):

        self.subscribers: dict[str, list[Callable]] = defaultdict(list)

        logger.info("Event Bus initialized.")

    def subscribe(self, event_name: str, callback: Callable) -> None:

        if not isinstance(event_name, str) or not event_name.strip():
            raise ValueError("Event name cannot be empty.")

        if not callable(callback):
            raise ValueError("Callback must be callable.")

        event_name = event_name.strip()

        if callback not in self.subscribers[event_name]:
            self.subscribers[event_name].append(callback)

        logger.info("Subscribed to event: %s", event_name)

    def unsubscribe(self, event_name: str, callback: Callable) -> None:

        if event_name not in self.subscribers:
            return

        if callback in self.subscribers[event_name]:
            self.subscribers[event_name].remove(callback)

        if not self.subscribers[event_name]:
            del self.subscribers[event_name]

    def publish(self, event_name: str, data: Any = None) -> None:

        if not isinstance(event_name, str) or not event_name.strip():
            raise ValueError("Event name cannot be empty.")

        event_name = event_name.strip()

        callbacks = list(self.subscribers.get(event_name, []))

        logger.info("Publishing event: %s", event_name)

        for callback in callbacks:
            try:
                callback(data)
            except Exception:
                logger.exception(
                    "Subscriber failed while handling event: %s",
                    event_name
                )

    def clear(self) -> None:

        self.subscribers.clear()

        logger.info("All event subscriptions cleared.")
