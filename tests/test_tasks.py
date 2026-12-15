"""Unit and integration tests for the task management application."""

from datetime import date, timedelta

import pytest

from todo_app.application.use_cases import (
    AccessDeniedError,
    AssignTaskUseCase,
    CompleteTaskUseCase,
    CreateTaskUseCase,
    GetTaskUseCase,
    StartTaskUseCase,
    TaskNotFoundError,
)
from todo_app.domain.task import (
    Priority,
    Project,
    ProjectId,
    Task,
    TaskId,
    TaskPriorityCalculator,
    TaskStatus,
    TaskValidationError,
    User,
    UserId,
    get_tasks_by_status,
)
from todo_app.infrastructure.in_memory_task_repository import InMemoryTaskRepository
from todo_app.infrastructure.senders import EmailSender, SmsSender


class RecordingSender:
    """Small test double for the notification dependency."""

    def __init__(self) -> None:
        self.sent_to: list[UserId] = []

    def send(self, recipient_id: UserId, message: str) -> None:
        self.sent_to.append(recipient_id)


def test_task_has_unique_id_and_starts_in_todo() -> None:
    first = Task(title="Підготувати звіт")
    second = Task(title="Перевірити пошту")

    assert first.id != second.id
    assert first.status is TaskStatus.TODO


def test_task_rejects_empty_title() -> None:
    with pytest.raises(TaskValidationError) as error:
        Task(title="   ")

    assert error.value.code == "VALIDATION_ERROR"


def test_task_allows_only_expected_status_transitions() -> None:
    task = Task(title="Зробити роботу")
    task.start()
    assert task.status is TaskStatus.IN_PROGRESS
    task.complete()
    assert task.status is TaskStatus.DONE

    with pytest.raises(TaskValidationError):
        task.complete()


def test_tasks_can_be_filtered_by_status() -> None:
    first = Task(title="Перше")
    second = Task(title="Друге")
    second.start()

    result = get_tasks_by_status([first, second], TaskStatus.IN_PROGRESS)

    assert result == [second]


def test_task_deadline_and_priority_calculator() -> None:
    today = date(2026, 12, 15)
    task = Task(title="Термінове", deadline=today - timedelta(days=1))

    assert task.is_overdue(today)
    assert TaskPriorityCalculator().calculate(today + timedelta(days=1), today) is Priority.HIGH
    assert TaskPriorityCalculator().calculate(today + timedelta(days=10), today) is Priority.LOW


def test_user_and_project_entities_accept_typed_ids() -> None:
    user = User(id=UserId("user-1"), name="Олена")
    project = Project(id=ProjectId("project-1"), name="Навчальний")

    assert user.id == "user-1"
    assert project.name == "Навчальний"


def test_get_task_returns_saved_task() -> None:
    repository = InMemoryTaskRepository()
    task = CreateTaskUseCase(repository).execute("Перевірити пошту")

    result = GetTaskUseCase(repository).execute(TaskId(str(task.id)))

    assert result.id == task.id
    assert result.title == "Перевірити пошту"


def test_get_task_reports_not_found() -> None:
    with pytest.raises(TaskNotFoundError) as error:
        GetTaskUseCase(InMemoryTaskRepository()).execute(TaskId("missing"))

    assert error.value.code == "NOT_FOUND"


def test_owner_can_start_and_complete_task() -> None:
    repository = InMemoryTaskRepository()
    owner_id = UserId("owner")
    task = CreateTaskUseCase(repository).execute("Моя робота", owner_id=owner_id)

    StartTaskUseCase(repository).execute(task.id, owner_id)
    CompleteTaskUseCase(repository).execute(task.id, owner_id)

    assert GetTaskUseCase(repository).execute(task.id).status is TaskStatus.DONE


def test_another_user_cannot_change_task() -> None:
    repository = InMemoryTaskRepository()
    owner_id = UserId("owner")
    task = CreateTaskUseCase(repository).execute("Моя робота", owner_id=owner_id)

    with pytest.raises(AccessDeniedError):
        StartTaskUseCase(repository).execute(task.id, UserId("someone-else"))

    assert GetTaskUseCase(repository).execute(task.id).status is TaskStatus.TODO


def test_assign_task_uses_injected_sender() -> None:
    repository = InMemoryTaskRepository()
    sender = RecordingSender()
    owner_id = UserId("owner")
    assignee_id = UserId("assignee")
    task = CreateTaskUseCase(repository).execute("Командна робота", owner_id=owner_id)

    assigned = AssignTaskUseCase(repository, sender).execute(
        task.id, assignee_id, owner_id
    )

    assert assigned.assignee_id == assignee_id
    assert sender.sent_to == [assignee_id]


def test_email_and_sms_senders_log_notifications(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level("INFO"):
        EmailSender().send(UserId("user-1"), "Email test")
        SmsSender().send(UserId("user-2"), "SMS test")

    assert "channel=email" in caplog.text
    assert "channel=sms" in caplog.text


def test_create_get_and_complete_work_together() -> None:
    repository = InMemoryTaskRepository()
    owner_id = UserId("owner")
    task = CreateTaskUseCase(repository).execute(
        "Підготувати звіт", "Зібрати матеріали", owner_id=owner_id
    )
    StartTaskUseCase(repository).execute(task.id, owner_id)
    CompleteTaskUseCase(repository).execute(task.id, owner_id)

    saved_task = GetTaskUseCase(repository).execute(task.id)

    assert saved_task.description == "Зібрати матеріали"
    assert saved_task.status is TaskStatus.DONE
