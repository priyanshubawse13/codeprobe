"""OpenAI GPT-based agent."""

from codeprobe.agents.base import BaseAgent
from codeprobe.config import settings


class OpenAIAgent(BaseAgent):
    """Agent that uses OpenAI API."""

    def __init__(self, model_name: str = "openai/gpt-4"):
        actual_model = model_name.split("/", 1)[1] if "/" in model_name else model_name
        super().__init__(actual_model)

    def generate_code(self, system_prompt: str, user_prompt: str) -> str:
        """Generate code using OpenAI API."""
        if not settings.OPENAI_API_KEY:
            return "# ERROR: OPENAI_API_KEY not set"

        try:
            from langchain_openai import ChatOpenAI
            llm = ChatOpenAI(
                model=self.model_name,
                temperature=0.1,
                api_key=settings.OPENAI_API_KEY,
                max_tokens=2048,
            )
            response = llm.invoke([
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ])
            return self.extract_code(response.content)
        except Exception as e:
            return f"# ERROR: Failed to generate code: {e}"
