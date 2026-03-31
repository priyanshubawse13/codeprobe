"""Base agent interface for LLM coding agents."""

import re
from abc import ABC, abstractmethod


class BaseAgent(ABC):
    """Abstract base class for coding agents."""

    def __init__(self, model_name: str):
        self.model_name = model_name

    @abstractmethod
    def generate_code(self, system_prompt: str, user_prompt: str) -> str:
        """Generate code from a prompt. Returns the raw code string."""
        pass

    def extract_code(self, response: str) -> str:
        """Strip markdown fences and explanations from model output."""
        # Try to extract code from markdown fences first
        pattern = r"```(?:python|python3|py)?\s*\n(.*?)```"
        matches = re.findall(pattern, response, re.DOTALL)
        if matches:
            # Return the longest code block
            return max(matches, key=len).strip()

        # Fallback: strip non-code lines
        lines = response.strip().split("\n")
        code_lines = []
        in_code = False
        for line in lines:
            stripped = line.strip()
            if stripped.startswith(("def ", "class ", "import ", "from ")):
                in_code = True
            if in_code:
                code_lines.append(line)

        if code_lines:
            return "\n".join(code_lines).strip()

        return response.strip()
