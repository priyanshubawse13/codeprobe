import pytest
from codeprobe.models import Task, GradingConfig, TestCase, Difficulty
from codeprobe.prompt_builder import build_prompt, get_system_prompt


class TestPromptBuilder:
    def test_build_prompt_includes_task(self):
        task = Task(
            id="test", name="Test", difficulty=Difficulty.EASY,
            category="test", prompt="Write a function foo().",
            grading=GradingConfig(),
        )
        prompt = build_prompt(task)
        assert "foo()" in prompt

    def test_build_prompt_includes_examples(self):
        task = Task(
            id="test", name="Test", difficulty=Difficulty.EASY,
            category="test", prompt="Write add(a, b).",
            grading=GradingConfig(
                test_cases=[TestCase(input_expr="add(1,2)", expected="3")]
            ),
        )
        prompt = build_prompt(task)
        assert "add(1,2)" in prompt
        assert "3" in prompt

    def test_system_prompt_exists(self):
        sp = get_system_prompt()
        assert len(sp) > 0
        assert "Python" in sp
