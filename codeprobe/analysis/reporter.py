"""Analytics and reporting."""

import json
import os
from datetime import datetime
from codeprobe.models import EvaluationResult
from codeprobe.analysis.classifier import classify_failures, get_hardest_tasks
from codeprobe.config import settings


def generate_report(results: list[EvaluationResult]) -> str:
    """Generate a text summary report."""
    if not results:
        return "No results to report."

    lines = []
    lines.append("=" * 60)
    lines.append("CodeProbe Evaluation Report")
    lines.append(f"Generated: {datetime.now().isoformat()}")
    lines.append(f"Total evaluations: {len(results)}")
    lines.append("=" * 60)

    # Overall stats
    passed = sum(1 for r in results if r.grade.passed)
    lines.append(f"\nOverall pass rate: {passed}/{len(results)} ({100*passed/len(results):.1f}%)")

    # Per-model stats
    models = set(r.model_name for r in results)
    lines.append("\n--- Per-Model Results ---")
    for model in sorted(models):
        model_results = [r for r in results if r.model_name == model]
        model_passed = sum(1 for r in model_results if r.grade.passed)
        rate = 100 * model_passed / len(model_results)
        lines.append(f"  {model}: {model_passed}/{len(model_results)} ({rate:.1f}%)")

    # Failure taxonomy
    taxonomy = classify_failures(results)
    lines.append("\n--- Failure Taxonomy ---")
    for category, count in sorted(taxonomy["overall"].items(), key=lambda x: x[1], reverse=True):
        lines.append(f"  {category}: {count}")

    # Hardest tasks
    hardest = get_hardest_tasks(results)
    lines.append("\n--- Hardest Tasks ---")
    for task_id, fail_rate in hardest[:10]:
        lines.append(f"  {task_id}: {100*fail_rate:.0f}% failure rate")

    lines.append("\n" + "=" * 60)
    return "\n".join(lines)


def save_results(results: list[EvaluationResult], filename: str | None = None) -> str:
    """Save results to JSON."""
    os.makedirs(settings.RESULTS_DIR, exist_ok=True)
    if not filename:
        filename = f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    filepath = os.path.join(settings.RESULTS_DIR, filename)

    data = []
    for r in results:
        data.append({
            "task_id": r.task_id,
            "model_name": r.model_name,
            "passed": r.grade.passed,
            "score": r.grade.score,
            "failure_category": r.grade.failure_category.value,
            "tests_passed": r.grade.tests_passed,
            "tests_total": r.grade.tests_total,
            "details": r.grade.details,
            "duration_ms": r.execution.duration_ms,
        })

    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)

    return filepath
