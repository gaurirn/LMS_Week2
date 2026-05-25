"""
Application Configuration

Pydantic-driven settings. Anything that varies between environments
(database URL, CORS, secrets, paging defaults) lives here so the rest
of the codebase never references env vars directly.
"""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly-typed application settings."""

    # ---- Application metadata --------------------------------------------
    APP_NAME: str = "Library Management System"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = (
        "Centralised library management API built with FastAPI, "
        "SQLAlchemy and SQLite."
    )
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = True

    # ---- Database --------------------------------------------------------
    DATABASE_URL: str = "sqlite:///./library.db"
    SQL_ECHO: bool = False

    # ---- Security --------------------------------------------------------
    # `SECRET_KEY` is reserved for future JWT-based auth.
    SECRET_KEY: str = "change-me-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    # ---- CORS ------------------------------------------------------------
    CORS_ALLOW_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: List[str] = ["*"]
    CORS_ALLOW_HEADERS: List[str] = ["*"]

    # ---- Pagination ------------------------------------------------------
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache()
def get_settings() -> Settings:
    """Return a cached Settings instance (singleton pattern)."""
    return Settings()


settings = get_settings()
