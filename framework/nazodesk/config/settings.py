"""Centralized application settings loaded from environment variables and ``.env``."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from nazodesk.config.constants import (
    APP_IDENTIFIER,
    APP_NAME,
    APP_VERSION,
    DEFAULT_DB_FILENAME,
    DEFAULT_LOG_FILENAME,
    DEFAULT_PLUGINS_DIRNAME,
    ORG_NAME,
)


class Settings(BaseSettings):
    """Typed, validated configuration for applications built on Nazodesk."""

    model_config = SettingsConfigDict(
        env_prefix="APP_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Working root for relative runtime paths (defaults to current working directory)
    base_dir: Path = Field(default_factory=Path.cwd)

    # Application Identity
    app_name: str = Field(default=APP_NAME)
    org_name: str = Field(default=ORG_NAME)
    app_version: str = Field(default=APP_VERSION)
    app_identifier: str = Field(default=APP_IDENTIFIER)

    # Runtime
    environment: Literal["development", "testing", "production"] = Field(default="development")
    debug: bool = Field(default=False)

    # Database
    database_path: Path = Field(default=Path("database") / DEFAULT_DB_FILENAME)
    database_url: str | None = Field(default=None)
    database_echo: bool = Field(default=False)

    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(default="INFO")
    log_dir: Path = Field(default=Path("logs"))
    log_filename: str = Field(default=DEFAULT_LOG_FILENAME)
    log_max_bytes: int = Field(default=5 * 1024 * 1024, ge=1024)
    log_backup_count: int = Field(default=5, ge=1)

    # Storage, Resources, Backups & Plugins
    backup_dir: Path = Field(default=Path("backups"))
    resources_dir: Path = Field(default=Path("resources"))
    plugins_dir: Path = Field(default=Path(DEFAULT_PLUGINS_DIRNAME))

    # Security
    secret_key: SecretStr | None = Field(default=None)

    # Optional Backend API Integration
    api_base_url: str = Field(default="http://127.0.0.1:8000")
    api_timeout_seconds: float = Field(default=15.0, gt=0)

    # UI Preferences
    theme: Literal["light"] = Field(default="light")
    custom_stylesheet_path: Path | None = Field(default=None)

    @field_validator("database_url", "custom_stylesheet_path", mode="before")
    @classmethod
    def _empty_str_to_none(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @model_validator(mode="after")
    def _resolve_relative_paths(self) -> Settings:
        self.base_dir = self.base_dir.resolve()
        for attr in ("database_path", "log_dir", "backup_dir", "resources_dir", "plugins_dir"):
            path_value: Path = getattr(self, attr)
            if not path_value.is_absolute():
                setattr(self, attr, (self.base_dir / path_value).resolve())
        if (
            self.custom_stylesheet_path is not None
            and not self.custom_stylesheet_path.is_absolute()
        ):
            self.custom_stylesheet_path = (self.base_dir / self.custom_stylesheet_path).resolve()
        return self

    @property
    def resolved_database_url(self) -> str:
        """Return an explicit database URL or construct a SQLite URL from ``database_path``."""
        if self.database_url:
            return self.database_url
        return f"sqlite:///{self.database_path.as_posix()}"

    def ensure_runtime_directories(self) -> None:
        """Create required runtime directories if they do not already exist."""
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.backup_dir.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached singleton application settings."""
    return Settings()


def clear_settings_cache() -> None:
    """Clear the cached settings instance (primarily for testing)."""
    get_settings.cache_clear()
