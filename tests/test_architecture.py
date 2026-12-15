"""Check that inner layers do not import the infrastructure layer."""

import ast
from pathlib import Path


def test_domain_and_application_do_not_import_infrastructure() -> None:
    project_root = Path(__file__).resolve().parents[1]
    source_files = [
        project_root / "todo_app" / "domain" / "task.py",
        project_root / "todo_app" / "application" / "task_repository.py",
        project_root / "todo_app" / "application" / "notification_sender.py",
        project_root / "todo_app" / "application" / "use_cases.py",
    ]

    for source_file in source_files:
        tree = ast.parse(source_file.read_text(encoding="utf-8"))
        imported_modules = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported_modules.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported_modules.append(node.module)

        assert not any(
            module.startswith("todo_app.infrastructure")
            for module in imported_modules
        ), f"{source_file.name} imports infrastructure"
