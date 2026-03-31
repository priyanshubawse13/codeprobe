"""Generate prompts for LLM coding agents."""

from codeprobe.models import Task

SYSTEM_PROMPT = """You are a Python coding assistant. You will be given a programming task.
Respond with ONLY the Python code that solves the task. Do not include any explanation,
markdown formatting, or code fences. Just the raw Python code."""


def build_prompt(task: Task) -> str:
    """Build the user prompt from a task definition."""
    prompt = task.prompt.strip()
    if task.grading.test_cases:
        examples = []
        for tc in task.grading.test_cases[:2]:
            examples.append(f"  {tc.input_expr} -> {tc.expected}")
        prompt += "\n\nExamples:\n" + "\n".join(examples)
    return prompt


def get_system_prompt() -> str:
    return SYSTEM_PROMPT
