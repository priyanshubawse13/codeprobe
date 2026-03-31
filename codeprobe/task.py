"""Task loading and validation from YAML files."""

import os
import yaml
from codeprobe.models import (
    Task, GradingConfig, TestCase, StructuralCheck, Difficulty,
)


def load_task(filepath: str) -> Task:
    """Load a task from a YAML file."""
    with open(filepath, "r") as f:
        data = yaml.safe_load(f)

    grading_data = data.get("grading", {})
    test_cases = []
    for tc in grading_data.get("test_cases", []):
        test_cases.append(TestCase(
            input_expr=tc["input"],
            expected=tc["expected"],
            description=tc.get("description", ""),
        ))

    structural_checks = []
    for check in grading_data.get("structural_checks", []):
        if isinstance(check, dict):
            for name, value in check.items():
                structural_checks.append(StructuralCheck(
                    name=name, rule=str(value), value=value,
                ))

    grading = GradingConfig(
        grading_type=grading_data.get("type", "unit_test"),
        timeout_seconds=grading_data.get("timeout_seconds", 10),
        test_cases=test_cases,
        structural_checks=structural_checks,
    )

    return Task(
        id=data["id"],
        name=data["name"],
        difficulty=Difficulty(data.get("difficulty", "medium")),
        category=data.get("category", "general"),
        prompt=data["prompt"],
        grading=grading,
        tags=data.get("tags", []),
    )


def load_all_tasks(tasks_dir: str) -> list[Task]:
    """Load all YAML tasks from a directory."""
    tasks = []
    for filename in sorted(os.listdir(tasks_dir)):
        if filename.endswith((".yaml", ".yml")):
            filepath = os.path.join(tasks_dir, filename)
            tasks.append(load_task(filepath))
    return tasks
