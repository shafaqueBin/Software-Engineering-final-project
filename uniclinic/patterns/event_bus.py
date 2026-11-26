"""Observer pattern for decoupling appointment lifecycle events from side effects."""

from typing import Callable

EventListener = Callable[[str, dict], None]


class AppointmentEventBus:
    """Publishes appointment events to subscribed listeners."""

    def __init__(self) -> None:
        self._listeners: list[EventListener] = []

    def subscribe(self, listener: EventListener) -> None:
        """Register a callback to receive (event_type, payload) notifications."""
        if listener not in self._listeners:
            self._listeners.append(listener)

    def publish(self, event_type: str, payload: dict) -> None:
        """Notify all registered listeners of an event."""
        for listener in self._listeners:
            listener(event_type, payload)
