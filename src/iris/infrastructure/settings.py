
from pathlib import Path

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):

    APP_NAME: str = "IRIS"

    APP_VERSION: str = "0.1.0"

    DEBUG: bool = True

    DATA_DIRECTORY: Path = PROJECT_ROOT / "data"

    LOG_DIRECTORY: Path = PROJECT_ROOT / "logs"

    OLLAMA_BASE_URL: str = "http://localhost:11434"

    OLLAMA_MODEL: str = "qwen3:4b-instruct"

    DATABASE_NAME: str = "iris.db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()

settings.DATA_DIRECTORY.mkdir(
    parents=True,
    exist_ok=True
)

settings.LOG_DIRECTORY.mkdir(
    parents=True,
    exist_ok=True
)
