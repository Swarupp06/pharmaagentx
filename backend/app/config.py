"""
Pharma Agent - Application Configuration
Uses pydantic-settings for environment variable management with validation.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List


class Settings(BaseSettings):
    # ── Application ──────────────────────────────────────────────────────────
    APP_NAME: str = "Pharma Agent AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    ALLOWED_ORIGINS: str = "http://localhost:4200,http://localhost:3000,http://localhost:5173"

    # ── Database ─────────────────────────────────────────────────────────────
    DATABASE_URL: str = "sqlite:///./pharma_agent.db"

    # ── JWT / Security ───────────────────────────────────────────────────────
    JWT_SECRET: str = Field(..., env="JWT_SECRET")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours

    # ── Groq AI ──────────────────────────────────────────────────────────────
    GROQ_API_KEY: str = Field(..., env="GROQ_API_KEY")
    GROQ_MODEL: str = "llama3-70b-8192"

    # ── Langfuse Observability ────────────────────────────────────────────────
    LANGFUSE_PUBLIC_KEY: str = Field(..., env="LANGFUSE_PUBLIC_KEY")
    LANGFUSE_SECRET_KEY: str = Field(..., env="LANGFUSE_SECRET_KEY")
    LANGFUSE_HOST: str = "https://cloud.langfuse.com"

    # ── File Uploads ─────────────────────────────────────────────────────────
    UPLOAD_DIR: str = "app/uploads"
    MAX_FILE_SIZE_MB: int = 10

    # ── Warehouse Mock ────────────────────────────────────────────────────────
    WAREHOUSE_API_URL: str = "http://localhost:8001"

    # ── Notifications ─────────────────────────────────────────────────────────
    MOCK_EMAIL_ENABLED: bool = True
    MOCK_WHATSAPP_ENABLED: bool = True
    NOTIFICATION_LOG_FILE: str = "logs/notifications.log"

    # ── Scheduler ─────────────────────────────────────────────────────────────
    REFILL_CHECK_INTERVAL_HOURS: int = 24
    PREDICTION_CRON_HOUR: int = 8
    PREDICTION_CRON_MINUTE: int = 0

    @property
    def allowed_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance – loaded once per application lifecycle."""
    return Settings()


settings = get_settings()
