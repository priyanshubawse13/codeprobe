"""Code execution orchestrator."""

from codeprobe.models import Task, ExecutionResult
from codeprobe.execution.sandbox import execute_code


def run_code_against_task(code: str, task: Task) -> list[tuple[str, ExecutionResult]]:
    """Run generated code against all test cases in a task."""
    results = []
    timeout = task.grading.timeout_seconds

    for tc in task.grading.test_cases:
        exec_result = execute_code(code, tc.input_expr, timeout=timeout)
        results.append((tc.expected, exec_result))

    return results
