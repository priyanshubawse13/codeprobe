import pytest
from codeprobe.models import (
    EvaluationResult, GradeResult, ExecutionResult, FailureCategory,
)
from codeprobe.analysis.classifier import classify_failures, get_hardest_tasks


def make_result(task_id, model, passed, category):
    return EvaluationResult(
        task_id=task_id, model_name=model, generated_code="",
        execution=ExecutionResult(),
        grade=GradeResult(
            passed=passed, score=1.0 if passed else 0.0,
            failure_category=category,
        ),
    )


class TestClassifier:
    def test_classify_all_pass(self):
        results = [
            make_result("t1", "m1", True, FailureCategory.PASS),
            make_result("t2", "m1", True, FailureCategory.PASS),
        ]
        taxonomy = classify_failures(results)
        assert taxonomy["overall"]["pass"] == 2

    def test_classify_mixed(self):
        results = [
            make_result("t1", "m1", True, FailureCategory.PASS),
            make_result("t1", "m1", False, FailureCategory.LOGIC_BUG),
            make_result("t2", "m2", False, FailureCategory.TIMEOUT),
        ]
        taxonomy = classify_failures(results)
        assert taxonomy["overall"]["pass"] == 1
        assert taxonomy["overall"]["logic_bug"] == 1
        assert taxonomy["overall"]["timeout"] == 1

    def test_hardest_tasks(self):
        results = [
            make_result("easy", "m1", True, FailureCategory.PASS),
            make_result("easy", "m2", True, FailureCategory.PASS),
            make_result("hard", "m1", False, FailureCategory.LOGIC_BUG),
            make_result("hard", "m2", False, FailureCategory.LOGIC_BUG),
        ]
        hardest = get_hardest_tasks(results)
        assert hardest[0][0] == "hard"
        assert hardest[0][1] == 1.0
