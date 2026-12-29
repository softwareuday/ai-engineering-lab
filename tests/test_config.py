"""Tests for configuration management."""

import pytest
from pydantic import ValidationError

from ai_toolkit.config import AppConfig, Environment, load_config
from ai_toolkit.exceptions import ConfigurationError


def test_default_config(clean_env: None) -> None:
    cfg = AppConfig.from_env()
    assert cfg.app_name == "AI Engineering Toolkit"
    assert cfg.environment == Environment.DEVELOPMENT
    assert cfg.log_level == "INFO"
    assert cfg.debug is False


def test_config_from_env(clean_env: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TOOLKIT_APP_NAME", "Custom App")
    monkeypatch.setenv("TOOLKIT_LOG_LEVEL", "debug")
    monkeypatch.setenv("TOOLKIT_ENVIRONMENT", "production")
    monkeypatch.setenv("TOOLKIT_DEBUG", "true")

    cfg = AppConfig.from_env()
    assert cfg.app_name == "Custom App"
    assert cfg.log_level == "DEBUG"  # normalised to uppercase
    assert cfg.environment == Environment.PRODUCTION
    assert cfg.debug is True


def test_invalid_log_level_rejected(clean_env: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TOOLKIT_LOG_LEVEL", "LOUD")
    with pytest.raises(ValidationError):
        AppConfig.from_env()


def test_empty_app_name_rejected(clean_env: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TOOLKIT_APP_NAME", "")
    with pytest.raises(ValidationError):
        AppConfig.from_env()


def test_invalid_environment_rejected(clean_env: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TOOLKIT_ENVIRONMENT", "space")
    with pytest.raises(ValidationError):
        AppConfig.from_env()


def test_load_config_from_env_file(clean_env: None, tmp_path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("TOOLKIT_APP_NAME=FromFile\nTOOLKIT_LOG_LEVEL=WARNING\n")
    cfg = load_config(env_file=env_file)
    assert cfg.app_name == "FromFile"
    assert cfg.log_level == "WARNING"


def test_load_config_wraps_validation_error(clean_env: None, tmp_path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("TOOLKIT_LOG_LEVEL=NOPE\n")
    with pytest.raises(ConfigurationError):
        load_config(env_file=env_file)