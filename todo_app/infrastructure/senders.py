"""Simple notification sender examples; no external services are used."""

import logging

from todo_app.domain.task import UserId


class EmailSender:
    def send(self, recipient_id: UserId, message: str) -> None:
        logging.info("event=notification.sent channel=email recipient_id=%s", recipient_id)


class SmsSender:
    def send(self, recipient_id: UserId, message: str) -> None:
        logging.info("event=notification.sent channel=sms recipient_id=%s", recipient_id)
