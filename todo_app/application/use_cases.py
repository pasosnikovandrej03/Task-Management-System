"""Application scenarios for managing tasks."""

from datetime import date

from todo_app.application.notification_sender import NotificationSender
from todo_app.application.task_repository import TaskRepository
from todo_app.domain.task import (
    Task,
    TaskId,
    TaskPriorityCalculator,
    TaskStatus,
    UserId,
    get_tasks_by_status,
)


class TaskNotFoundError(LookupError):
    """Raised when a requested task does not exist."""

    code = "NOT_FOUND"


class AccessDeniedError(PermissionError):
    """Raised when a user tries to change a task they do not own."""

    code = "ACCESS_DENIED"


class CreateTaskUseCase:
    def __init__(self, repository: TaskRepository) -> None:
        self.repository = repository

    def execute(
        self,
        title: str,
        description: str = "",
        owner_id: UserId = UserId("demo-user"),
        deadline: date | None = None,
    ) -> Task:
        task = Task(
            title=title,
            description=description,
            owner_id=owner_id,
            deadline=deadline,
            priority=TaskPriorityCalculator().calculate(deadline),
        )
        self.repository.save(task)
        return task


class GetTaskUseCase:
    def __init__(self, repository: TaskRepository) -> None:
        self.repository = repository

    def execute(self, task_id: TaskId) -> Task:
        return _get_existing_task(self.repository, task_id)


class StartTaskUseCase:
    def __init__(self, repository: TaskRepository) -> None:
        self.repository = repository

    def execute(self, task_id: TaskId, user_id: UserId) -> Task:
        task = _get_existing_task(self.repository, task_id)
        _check_owner(task, user_id)
        task.start()
        self.repository.save(task)
        return task


class CompleteTaskUseCase:
    def __init__(self, repository: TaskRepository) -> None:
        self.repository = repository

    def execute(self, task_id: TaskId, user_id: UserId) -> Task:
        task = _get_existing_task(self.repository, task_id)
        _check_owner(task, user_id)
        task.complete()
        self.repository.save(task)
        return task


class AssignTaskUseCase:
    def __init__(
        self, repository: TaskRepository, notification_sender: NotificationSender
    ) -> None:
        self.repository = repository
        self.notification_sender = notification_sender

    def execute(
        self, task_id: TaskId, assignee_id: UserId, owner_id: UserId
    ) -> Task:
        task = _get_existing_task(self.repository, task_id)
        _check_owner(task, owner_id)
        task.assignee_id = assignee_id
        self.repository.save(task)
        self.notification_sender.send(
            assignee_id, f"Вам призначено завдання: {task.title}"
        )
        return task


class ListTasksUseCase:
    def __init__(self, repository: TaskRepository) -> None:
        self.repository = repository

    def execute(
        self, status: TaskStatus | None = None, owner_id: UserId | None = None
    ) -> list[Task]:
        tasks = self.repository.get_all()
        if status is not None:
            tasks = get_tasks_by_status(tasks, status)
        if owner_id is not None:
            tasks = [task for task in tasks if task.owner_id == owner_id]
        return tasks


def _check_owner(task: Task, user_id: UserId) -> None:
    if task.owner_id != user_id:
        raise AccessDeniedError("Змінювати завдання може лише його власник.")


def _get_existing_task(repository: TaskRepository, task_id: TaskId) -> Task:
    task = repository.get_by_id(task_id)
    if task is None:
        raise TaskNotFoundError(f"Завдання з ID {task_id} не знайдено.")
    return task
