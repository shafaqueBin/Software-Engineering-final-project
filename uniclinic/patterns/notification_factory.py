"""Factory Method pattern for creating clinic notification channels."""

from abc import ABC, abstractmethod


class Notifier(ABC):
    """Abstract notification sender."""

    channel: str

    @abstractmethod
    def send(self, recipient: str, message: str) -> bool:
        """Send a message to the recipient and return True on success."""


class EmailNotifier(Notifier):
    """Sends notifications via email."""

    channel = "email"

    def __init__(self) -> None:
        self.sent_messages: list[tuple[str, str]] = []

    def send(self, recipient: str, message: str) -> bool:
        if not recipient or not message:
            return False
        self.sent_messages.append((recipient, message))
        return True


class SMSNotifier(Notifier):
    """Sends notifications via SMS."""

    channel = "sms"

    def __init__(self) -> None:
        self.sent_messages: list[tuple[str, str]] = []

    def send(self, recipient: str, message: str) -> bool:
        if not recipient or not message:
            return False
        self.sent_messages.append((recipient, message))
        return True


class NotificationFactory:
    """Creates Notifier instances by channel name."""

    _channels: dict[str, type[Notifier]] = {
        "email": EmailNotifier,
        "sms": SMSNotifier,
    }

    @classmethod
    def create_notifier(cls, channel: str) -> Notifier:
        """Instantiate and return a Notifier for the requested channel."""
        notifier_cls = cls._channels.get(channel.lower())
        if notifier_cls is None:
            raise ValueError(f"Unsupported notification channel: {channel}")
        return notifier_cls()
