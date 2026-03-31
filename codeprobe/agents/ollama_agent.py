"""Ollama-based local LLM agent."""

import httpx
from codeprobe.agents.base import BaseAgent
from codeprobe.config import settings


class OllamaAgent(BaseAgent):
    """Agent that uses local Ollama models."""

    def __init__(self, model_name: str):
        self.full_name = model_name
        actual_model = model_name.split("/", 1)[1] if "/" in model_name else model_name
        super().__init__(actual_model)
        self.base_url = settings.OLLAMA_BASE_URL

    def generate_code(self, system_prompt: str, user_prompt: str) -> str:
        """Generate code using Ollama chat API."""
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
            "options": {
                "temperature": 0.1,
                "num_predict": 2048,
            },
        }

        try:
            response = httpx.post(url, json=payload, timeout=120.0)
            response.raise_for_status()
            data = response.json()
            raw = data.get("message", {}).get("content", "")
            return self.extract_code(raw)
        except Exception as e:
            return f"# ERROR: Failed to generate code: {e}"
