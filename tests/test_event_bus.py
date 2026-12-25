
import pytest

from iris.core.event_bus import EventBus


def test_initialization():
    bus = EventBus()

    assert len(bus.subscribers) == 0


def test_subscribe():
    bus = EventBus()

    def callback(data):
        pass

    bus.subscribe("test_event", callback)

    assert callback in bus.subscribers["test_event"]


def test_publish():
    bus = EventBus()
    received = []

    def callback(data):
        received.append(data)

    bus.subscribe("test_event", callback)
    bus.publish("test_event", {"message": "Hello"})

    assert received == [{"message": "Hello"}]


def test_unsubscribe():
    bus = EventBus()

    def callback(data):
        pass

    bus.subscribe("test_event", callback)
    bus.unsubscribe("test_event", callback)

    assert callback not in bus.subscribers.get("test_event", [])


def test_duplicate_subscription():
    bus = EventBus()

    def callback(data):
        pass

    bus.subscribe("test_event", callback)
    bus.subscribe("test_event", callback)

    assert len(bus.subscribers["test_event"]) == 1


def test_multiple_subscribers():
    bus = EventBus()
    received = []

    bus.subscribe("test_event", lambda data: received.append("first"))
    bus.subscribe("test_event", lambda data: received.append("second"))

    bus.publish("test_event")

    assert received == ["first", "second"]


def test_invalid_event_name():
    bus = EventBus()

    with pytest.raises(ValueError):
        bus.subscribe("", lambda data: None)


def test_invalid_callback():
    bus = EventBus()

    with pytest.raises(ValueError):
        bus.subscribe("test_event", "not_callable")


def test_clear():
    bus = EventBus()

    bus.subscribe("test_event", lambda data: None)
    bus.clear()

    assert len(bus.subscribers) == 0


def test_subscriber_error_does_not_stop_other_subscribers():
    bus = EventBus()
    received = []

    def failing_callback(data):
        raise RuntimeError("Test error")

    def successful_callback(data):
        received.append(data)

    bus.subscribe("test_event", failing_callback)
    bus.subscribe("test_event", successful_callback)

    bus.publish("test_event", "Hello")

    assert received == ["Hello"]
