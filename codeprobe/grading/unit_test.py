"""Unit test based grading."""

from codeprobe.models import ExecutionResult


def check_test_case(expected: str, exec_result: ExecutionResult) -> bool:
    """Check if execution output matches expected value."""
    if exec_result.exit_code != 0 or exec_result.timed_out:
        return False

    actual = exec_result.stdout.strip()
    expected_clean = expected.strip()

    # Direct match
    if actual == expected_clean:
        return True

    # Try eval for structural comparison (lists, tuples, etc.)
    try:
        actual_val = eval(actual)
        expected_val = eval(expected_clean)

        # For lists/sets where order might not matter
        if isinstance(actual_val, (list, tuple)) and isinstance(expected_val, (list, tuple)):
            if sorted(map(str, actual_val)) == sorted(map(str, expected_val)):
                return True

        return actual_val == expected_val
    except Exception:
        return False
