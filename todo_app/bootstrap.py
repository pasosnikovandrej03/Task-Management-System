"""Build the application and connect its components."""

from todo_app.application.use_cases import (
    AssignTaskUseCase,
    CompleteTaskUseCase,
    CreateTaskUseCase,
    GetTaskUseCase,
    ListTasksUseCase,
    StartTaskUseCase,
)
from todo_app.domain.task import UserId
from todo_app.infrastructure.in_memory_task_repository import InMemoryTaskRepository
from todo_app.infrastructure.senders import EmailSender
from todo_app.interface_adapters.task_adapter import TaskController, TaskPresenter


def create_application() -> TaskController:
    repository = InMemoryTaskRepository()
    presenter = TaskPresenter()
    notification_sender = EmailSender()
    return TaskController(
        create_task=CreateTaskUseCase(repository),
        get_task=GetTaskUseCase(repository),
        start_task=StartTaskUseCase(repository),
        complete_task=CompleteTaskUseCase(repository),
        list_tasks=ListTasksUseCase(repository),
        assign_task=AssignTaskUseCase(repository, notification_sender),
        presenter=presenter,
        current_user_id=UserId("demo-user"),
    )
