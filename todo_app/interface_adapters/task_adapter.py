"""Controller, presenter, and view model for task operations."""

from dataclasses import dataclass

from todo_app.application.use_cases import (
    AssignTaskUseCase,
    CompleteTaskUseCase,
    CreateTaskUseCase,
    GetTaskUseCase,
    ListTasksUseCase,
    StartTaskUseCase,
)
from todo_app.domain.task import Task, TaskId, UserId


@dataclass
class TaskViewModel:
    id: str
    title: str
    description: str
    status: str
    owner_id: str
    assignee_id: str
    priority: str
    deadline: str


class TaskPresenter:
    def present(self, task: Task) -> TaskViewModel:
        return TaskViewModel(
            id=str(task.id),
            title=task.title,
            description=task.description,
            status=task.status.value,
            owner_id=str(task.owner_id),
            assignee_id=str(task.assignee_id or "—"),
            priority=task.priority.value,
            deadline=task.deadline.isoformat() if task.deadline else "—",
        )

    def present_list(self, tasks: list[Task]) -> list[TaskViewModel]:
        return [self.present(task) for task in tasks]


class TaskController:
    def __init__(
        self,
        create_task: CreateTaskUseCase,
        get_task: GetTaskUseCase,
        start_task: StartTaskUseCase,
        complete_task: CompleteTaskUseCase,
        list_tasks: ListTasksUseCase,
        assign_task: AssignTaskUseCase,
        presenter: TaskPresenter,
        current_user_id: UserId = UserId("demo-user"),
    ) -> None:
        self.create_task = create_task
        self.get_task = get_task
        self.start_task = start_task
        self.complete_task = complete_task
        self.list_tasks = list_tasks
        self.assign_task = assign_task
        self.presenter = presenter
        self.current_user_id = current_user_id

    def create(self, title: str, description: str = "") -> TaskViewModel:
        task = self.create_task.execute(
            title, description, owner_id=self.current_user_id
        )
        return self.presenter.present(task)

    def get(self, task_id: str) -> TaskViewModel:
        task = self.get_task.execute(TaskId(task_id))
        return self.presenter.present(task)

    def start(self, task_id: str) -> TaskViewModel:
        task = self.start_task.execute(TaskId(task_id), self.current_user_id)
        return self.presenter.present(task)

    def complete(self, task_id: str) -> TaskViewModel:
        task = self.complete_task.execute(TaskId(task_id), self.current_user_id)
        return self.presenter.present(task)

    def assign(self, task_id: str, assignee_id: str) -> TaskViewModel:
        task = self.assign_task.execute(
            TaskId(task_id), UserId(assignee_id), self.current_user_id
        )
        return self.presenter.present(task)

    def list_all(self) -> list[TaskViewModel]:
        tasks = self.list_tasks.execute()
        return self.presenter.present_list(tasks)
