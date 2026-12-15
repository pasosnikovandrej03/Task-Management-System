"""Command-line interface for Task Management System."""

import logging

from todo_app.bootstrap import create_application
from todo_app.interface_adapters.task_adapter import TaskViewModel


def show_task(task: TaskViewModel) -> None:
    print(f"ID: {task.id}")
    print(f"Назва: {task.title}")
    print(f"Опис: {task.description or '—'}")
    print(f"Статус: {task.status}")
    print(f"Власник: {task.owner_id}; виконавець: {task.assignee_id}")
    print(f"Пріоритет: {task.priority}; термін: {task.deadline}")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    app = create_application()

    while True:
        print("\n=== Task Management System ===")
        print("1. Створити завдання")
        print("2. Переглянути завдання")
        print("3. Почати виконання завдання")
        print("4. Завершити завдання")
        print("5. Переглянути всі завдання")
        print("6. Призначити завдання користувачу")
        print("0. Вихід")

        choice = input("Оберіть дію: ").strip()
        if choice == "0":
            print("До побачення!")
            break

        try:
            if choice == "1":
                task = app.create(input("Назва: "), input("Опис: "))
                show_task(task)
                logging.info(
                    "event=task.created task_id=%s owner_id=%s", task.id, task.owner_id
                )
            elif choice == "2":
                show_task(app.get(input("ID завдання: ").strip()))
            elif choice == "3":
                task = app.start(input("ID завдання: ").strip())
                show_task(task)
                logging.info("event=task.started task_id=%s", task.id)
            elif choice == "4":
                task = app.complete(input("ID завдання: ").strip())
                show_task(task)
                logging.info("event=task.completed task_id=%s", task.id)
            elif choice == "5":
                tasks = app.list_all()
                if not tasks:
                    print("Завдань поки немає.")
                for task in tasks:
                    show_task(task)
                    print()
            elif choice == "6":
                task = app.assign(
                    input("ID завдання: ").strip(),
                    input("ID виконавця: ").strip(),
                )
                show_task(task)
                logging.info(
                    "event=task.assigned task_id=%s assignee_id=%s",
                    task.id,
                    task.assignee_id,
                )
            else:
                print("Невідома команда. Введіть число від 0 до 6.")
        except (ValueError, LookupError, PermissionError) as error:
            error_code = getattr(error, "code", "ERROR")
            print(f"Помилка [{error_code}]: {error}")
            logging.warning(
                "event=task.operation_failed error_code=%s message=%s",
                error_code,
                error,
            )


if __name__ == "__main__":
    main()
