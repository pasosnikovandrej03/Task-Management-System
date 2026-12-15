"""Small domain model and rules for tasks."""

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import NewType, Sequence
from uuid import uuid4


UserId = NewType("UserId", str)
ProjectId = NewType("ProjectId", str)
TaskId = NewType("TaskId", str)


class TaskStatus(Enum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


class Priority(Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class TaskValidationError(ValueError):
    """Raised when task data or a status change is invalid."""

    code = "VALIDATION_ERROR"


@dataclass
class User:
    id: UserId
    name: str
    email: str = ""
    phone: str = ""


@dataclass
class Project:
    id: ProjectId
    name: str


@dataclass
class Task:
    title: str
    owner_id: UserId = UserId("demo-user")
    description: str = ""
    id: TaskId = field(default_factory=lambda: TaskId(str(uuid4())))
    status: TaskStatus = TaskStatus.TODO
    assignee_id: UserId | None = None
    project_id: ProjectId | None = None
    priority: Priority = Priority.MEDIUM
    deadline: date | None = None

    def __post_init__(self) -> None:
        self.title = self.title.strip()
        if not self.title:
            raise TaskValidationError("Назва завдання не може бути порожньою.")

    def start(self) -> None:
        if self.status is not TaskStatus.TODO:
            raise TaskValidationError("Почати можна лише завдання зі статусом TODO.")
        self.status = TaskStatus.IN_PROGRESS

    def complete(self) -> None:
        if self.status is not TaskStatus.IN_PROGRESS:
            raise TaskValidationError(
                "Завершити можна лише завдання зі статусом IN_PROGRESS."
            )
        self.status = TaskStatus.DONE

    def is_overdue(self, today: date | None = None) -> bool:
        current_date = today or date.today()
        return (
            self.deadline is not None
            and self.deadline < current_date
            and self.status is not TaskStatus.DONE
        )


class TaskPriorityCalculator:
    """Choose a simple priority from the time remaining to the deadline."""

    def calculate(self, deadline: date | None, today: date | None = None) -> Priority:
        if deadline is None:
            return Priority.MEDIUM
        days_left = (deadline - (today or date.today())).days
        if days_left <= 2:
            return Priority.HIGH
        if days_left <= 7:
            return Priority.MEDIUM
        return Priority.LOW


def get_tasks_by_status(
    tasks: Sequence[Task], status: TaskStatus
) -> list[Task]:
    """Return tasks that have the requested status."""
    return [task for task in tasks if task.status is status]
