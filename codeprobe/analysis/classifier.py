"""Failure taxonomy classifier."""

from collections import Counter
from codeprobe.models import EvaluationResult, FailureCategory


def classify_failures(results: list[EvaluationResult]) -> dict:
    """Classify failures across evaluation results."""
    category_counts = Counter()
    model_failures: dict[str, Counter] = {}
    task_failures: dict[str, Counter] = {}

    for r in results:
        cat = r.grade.failure_category
        category_counts[cat.value] += 1

        if r.model_name not in model_failures:
            model_failures[r.model_name] = Counter()
        model_failures[r.model_name][cat.value] += 1

        if r.task_id not in task_failures:
            task_failures[r.task_id] = Counter()
        task_failures[r.task_id][cat.value] += 1

    return {
        "overall": dict(category_counts),
        "by_model": {m: dict(c) for m, c in model_failures.items()},
        "by_task": {t: dict(c) for t, c in task_failures.items()},
    }


def get_hardest_tasks(results: list[EvaluationResult]) -> list[tuple[str, float]]:
    """Return tasks sorted by failure rate (hardest first)."""
    task_results: dict[str, list[bool]] = {}
    for r in results:
        if r.task_id not in task_results:
            task_results[r.task_id] = []
        task_results[r.task_id].append(r.grade.passed)

    task_rates = []
    for task_id, passes in task_results.items():
        fail_rate = 1 - (sum(passes) / len(passes))
        task_rates.append((task_id, fail_rate))

    return sorted(task_rates, key=lambda x: x[1], reverse=True)
