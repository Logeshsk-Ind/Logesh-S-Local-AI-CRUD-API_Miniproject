import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    database_url: str
    ollama_url: str
    model_name: str
    timeout: float

    @classmethod
    def from_environment(cls) -> "Settings":
        try:
            timeout = float(os.getenv("TIMEOUT", "120"))
        except ValueError as exc:
            raise RuntimeError("TIMEOUT must be a positive number of seconds.") from exc

        if timeout <= 0:
            raise RuntimeError("TIMEOUT must be a positive number of seconds.")

        return cls(
            database_url=os.getenv("DATABASE_URL", "sqlite:///./local_ai_api.db"),
            ollama_url=os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/"),
            model_name=os.getenv("MODEL_NAME", "llama3.2:3b"),
            timeout=timeout,
        )


settings = Settings.from_environment()
