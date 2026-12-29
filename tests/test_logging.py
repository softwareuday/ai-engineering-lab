"""Tests for logging configuration."""

import logging
from pathlib import Path

from ai_toolkit.logging_config import configure_logging, get_logger


def test_configure_logging_sets_level() -> None:
    configure_logging(level="DEBUG")
    assert logging.getLogger().level == logging.DEBUG


def test_configure_logging_adds_console_handler() -> None:
    configure_logging(level="INFO")
    stream_handlers = [
        h for h in logging.getLogger().handlers if isinstance(h, logging.StreamHandler)
    ]
    assert len(stream_handlers) >= 1


def test_configure_logging_adds_file_handler(tmp_path: Path) -> None:
    log_file = tmp_path / "logs" / "test.log"
    configure_logging(level="INFO", log_file=log_file)

    file_handlers = [
        h for h in logging.getLogger().handlers if isinstance(h, logging.FileHandler)
    ]
    assert len(file_handlers) == 1
    assert log_file.parent.exists()
    assert Path(file_handlers[0].baseFilename) == log_file


def test_configure_logging_is_idempotent() -> None:
    configure_logging(level="INFO")
    first = len(logging.getLogger().handlers)
    configure_logging(level="INFO")
    second = len(logging.getLogger().handlers)
    assert first == second


def test_get_logger_returns_named_logger() -> None:
    logger = get_logger("test.module")
    assert logger.name == "test.module"