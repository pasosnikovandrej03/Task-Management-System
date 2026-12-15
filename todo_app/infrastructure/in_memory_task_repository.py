"""In-memory task storage."""

from todo_app.application.task_repository import TaskRepository
from todo_app.domain.task import Task, TaskId


class InMemoryTaskRepository(TaskRepository):
    def __init__(self) -> None:
        self._tasks: dict[TaskId, Task] = {}

    def save(self, task: Task) -> None:
        self._tasks[task.id] = task

    def get_by_id(self, task_id: TaskId) -> Task | None:
        return self._tasks.get(task_id)

    def get_all(self) -> list[Task]:
        return list(self._tasks.values())
