"""Main grading orchestrator."""

from codeprobe.models import Task, GradeResult, FailureCategory, ExecutionResult
from codeprobe.grading.unit_test import check_test_case
from codeprobe.grading.ast_checker import check_structure
from codeprobe.execution.runner import run_code_against_task


def grade_submission(code: str, task: Task) -> GradeResult:
    """Grade a code submission against a task."""

    # Check for obvious errors in the code itself
    if code.startswith("# ERROR:"):
        return GradeResult(
            passed=False, score=0.0, tests_passed=0,
            tests_total=len(task.grading.test_cases),
            failure_category=FailureCategory.RUNTIME_ERROR,
            details=code,
        )

    # Run structural checks
    structural_issues = check_structure(code, task.grading.structural_checks)

    # Run test cases
    test_results = run_code_against_task(code, task)
    tests_passed = 0
    tests_total = len(test_results)
    failure_details = []

    for expected, exec_result in test_results:
        if check_test_case(expected, exec_result):
            tests_passed += 1
        else:
            detail = f"Expected {expected}, got stdout='{exec_result.stdout}'"
            if exec_result.stderr:
                detail += f", stderr='{exec_result.stderr[:200]}'"
            if exec_result.timed_out:
                detail += " (TIMED OUT)"
            failure_details.append(detail)

    score = tests_passed / tests_total if tests_total > 0 else 0.0
    passed = tests_passed == tests_total and len(structural_issues) == 0

    # Determine failure category
    if passed:
        category = FailureCategory.PASS
    elif structural_issues:
        category = FailureCategory.STRUCTURAL_VIOLATION
    elif any(r[1].timed_out for r in test_results):
        category = FailureCategory.TIMEOUT
    elif any(r[1].exit_code != 0 and "SyntaxError" in r[1].stderr for r in test_results):
        category = FailureCategory.SYNTAX_ERROR
    elif any(r[1].exit_code != 0 for r in test_results):
        category = FailureCategory.RUNTIME_ERROR
    elif tests_passed > 0:
        category = FailureCategory.EDGE_CASE_MISS
    else:
        category = FailureCategory.LOGIC_BUG

    return GradeResult(
        passed=passed,
        score=score,
        tests_passed=tests_passed,
        tests_total=tests_total,
        failure_category=category,
        details="\n".join(failure_details),
        structural_issues=structural_issues,
    )
