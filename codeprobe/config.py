import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    MAX_EXECUTION_TIME: int = int(os.getenv("MAX_EXECUTION_TIME", "30"))
    SANDBOX_MODE: str = os.getenv("SANDBOX_MODE", "subprocess")
    RESULTS_DIR: str = os.getenv("RESULTS_DIR", "./results")


settings = Settings()
