"""Storage interface used by application scenarios."""

from abc import ABC, abstractmethod

from todo_app.domain.task import Task, TaskId


class TaskRepository(ABC):
    @abstractmethod
    def save(self, task: Task) -> None:
        """Store a task."""

    @abstractmethod
    def get_by_id(self, task_id: TaskId) -> Task | None:
        """Return a task, or None when it does not exist."""

    @abstractmethod
    def get_all(self) -> list[Task]:
        """Return all stored tasks."""
