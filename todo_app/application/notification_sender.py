"""Notification contract used when a task is assigned."""

from typing import Protocol

from todo_app.domain.task import UserId


class NotificationSender(Protocol):
    def send(self, recipient_id: UserId, message: str) -> None:
        """Send a notification to a user."""
