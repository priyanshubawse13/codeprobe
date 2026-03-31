import pytest
import tempfile
import os
from codeprobe.task import load_task


SAMPLE_YAML = """
id: test_task
name: Test Task
difficulty: easy
category: test
prompt: |
  Write a function foo() that returns 42.
grading:
  type: unit_test
  timeout_seconds: 5
  test_cases:
    - input: "foo()"
      expected: "42"
  structural_checks:
    - no_builtin_sort: true
"""


class TestTaskLoading:
    def test_load_valid_task(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write(SAMPLE_YAML)
            tmp = f.name
        try:
            task = load_task(tmp)
            assert task.id == "test_task"
            assert task.name == "Test Task"
            assert len(task.grading.test_cases) == 1
            assert task.grading.test_cases[0].expected == "42"
        finally:
            os.unlink(tmp)

    def test_task_has_structural_checks(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write(SAMPLE_YAML)
            tmp = f.name
        try:
            task = load_task(tmp)
            assert len(task.grading.structural_checks) == 1
            assert task.grading.structural_checks[0].name == "no_builtin_sort"
        finally:
            os.unlink(tmp)
