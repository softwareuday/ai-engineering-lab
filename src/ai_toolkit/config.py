"""Configuration management using Pydantic."""

from __future__ import annotations

import os
from collections.abc import Mapping
from enum import Enum
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError, field_validator

from ai_toolkit.exceptions import ConfigurationError


class Environment(str, Enum):
    """Supported runtime environments."""

    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class AppConfig(BaseModel):
    """Immutable, validated application configuration."""

    app_name: str = Field(default="AI Engineering Toolkit", min_length=1)
    environment: Environment = Environment.DEVELOPMENT
    log_level: str = Field(default="INFO")
    debug: bool = Field(default=False)

    # Day 3: API client settings
    api_base_url: str = Field(default="https://jsonplaceholder.typicode.com", min_length=1)
    api_timeout: float = Field(default=10.0, gt=0)

    @field_validator("log_level")
    @classmethod
    def _validate_log_level(cls, value: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        upper = value.upper()
        if upper not in allowed:
            raise ValueError(f"log_level must be one of {sorted(allowed)}, got {value!r}")
        return upper

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> "AppConfig":
        """Build config from an env-style mapping (defaults to os.environ)."""
        source = env if env is not None else os.environ
        data = {
            "app_name": source.get("TOOLKIT_APP_NAME", "AI Engineering Toolkit"),
            "environment": source.get("TOOLKIT_ENVIRONMENT", "development"),
            "log_level": source.get("TOOLKIT_LOG_LEVEL", "INFO"),
            "debug": source.get("TOOLKIT_DEBUG", "false"),
            "api_base_url": source.get(
                "TOOLKIT_API_BASE_URL", "https://jsonplaceholder.typicode.com"
            ),
            "api_timeout": source.get("TOOLKIT_API_TIMEOUT", "10.0"),
        }
        return cls.model_validate(data)


def load_config(env_file: str | Path | None = ".env") -> AppConfig:
    """Load configuration, optionally from a .env file, then validate.

    Raises:
        ConfigurationError: If validation fails.
    """
    if env_file is not None:
        path = Path(env_file)
        if path.exists():
            load_dotenv(path, override=False)

    try:
        return AppConfig.from_env()
    except ValidationError as exc:
        raise ConfigurationError(f"Invalid configuration: {exc}") from exc