import pytest
from codeprobe.models import Task, GradingConfig, TestCase, Difficulty, FailureCategory
from codeprobe.grading.grader import grade_submission


def make_task(test_cases):
    return Task(
        id="test", name="Test", difficulty=Difficulty.EASY,
        category="test", prompt="test",
        grading=GradingConfig(test_cases=test_cases, timeout_seconds=5),
    )


class TestGrader:
    def test_correct_code_passes(self):
        task = make_task([TestCase(input_expr="add(2, 3)", expected="5")])
        code = "def add(a, b):\n    return a + b"
        result = grade_submission(code, task)
        assert result.passed
        assert result.score == 1.0
        assert result.failure_category == FailureCategory.PASS

    def test_wrong_code_fails(self):
        task = make_task([TestCase(input_expr="add(2, 3)", expected="5")])
        code = "def add(a, b):\n    return a * b"
        result = grade_submission(code, task)
        assert not result.passed
        assert result.failure_category == FailureCategory.EDGE_CASE_MISS or \
               result.failure_category == FailureCategory.LOGIC_BUG

    def test_syntax_error_detected(self):
        task = make_task([TestCase(input_expr="foo()", expected="42")])
        code = "def foo(:\n    return 42"
        result = grade_submission(code, task)
        assert not result.passed

    def test_error_code_detected(self):
        task = make_task([TestCase(input_expr="foo()", expected="42")])
        code = "# ERROR: Failed to generate"
        result = grade_submission(code, task)
        assert not result.passed
        assert result.failure_category == FailureCategory.RUNTIME_ERROR

    def test_partial_pass(self):
        task = make_task([
            TestCase(input_expr="add(1, 1)", expected="2"),
            TestCase(input_expr="add(0, 0)", expected="0"),
            TestCase(input_expr="add(-1, 1)", expected="0"),
        ])
        code = "def add(a, b):\n    return a + b"
        result = grade_submission(code, task)
        assert result.passed
        assert result.tests_passed == 3
