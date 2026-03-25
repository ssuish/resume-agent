from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

try:
    from google.cloud import secretmanager
except ImportError:
    secretmanager = None


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    gemini_model: str = Field(default="gemini-2.5-flash", alias="GEMINI_MODEL")
    request_timeout_seconds: int = Field(default=30, alias="REQUEST_TIMEOUT_SECONDS")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    input_text_char_limit: int = Field(default=40000, alias="INPUT_TEXT_CHAR_LIMIT")
    vertex_project_id: str = Field(default="", alias="VERTEX_PROJECT_ID")
    vertex_location: str = Field(default="", alias="VERTEX_LOCATION")

    rate_limit_enabled: bool = Field(default=False, alias="RATE_LIMIT_ENABLED")
    rate_limit_rps: float = Field(default=1.0, alias="RATE_LIMIT_RPS")
    rate_limit_burst: int = Field(default=3, alias="RATE_LIMIT_BURST")

@lru_cache
def get_settings() -> Settings:
    return Settings()
