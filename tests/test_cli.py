"""Tests for the CLI."""

import pytest

from ai_toolkit import __version__
from ai_toolkit.cli import build_parser, run


def test_parser_accepts_known_command() -> None:
    args = build_parser().parse_args(["info"])
    assert args.command == "info"


def test_run_info_command(clean_env: None, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.setenv("TOOLKIT_LOG_LEVEL", "INFO")
    exit_code = run(["info"])
    out = capsys.readouterr().out
    assert exit_code == 0
    assert "Application:" in out
    assert __version__ in out


def test_run_sysinfo_command(clean_env: None, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.setenv("TOOLKIT_LOG_LEVEL", "INFO")
    exit_code = run(["sysinfo"])
    out = capsys.readouterr().out
    assert exit_code == 0
    assert "Python:" in out


def test_run_config_command(clean_env: None, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.setenv("TOOLKIT_LOG_LEVEL", "INFO")
    exit_code = run(["config"])
    out = capsys.readouterr().out
    assert exit_code == 0
    assert "app_name" in out
    assert "log_level" in out


def test_run_defaults_to_info(clean_env: None, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.setenv("TOOLKIT_LOG_LEVEL", "INFO")
    exit_code = run([])
    out = capsys.readouterr().out
    assert exit_code == 0
    assert "Application:" in out


def test_run_handles_config_error(clean_env: None, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.setenv("TOOLKIT_LOG_LEVEL", "INVALID")
    exit_code = run(["info"])
    err = capsys.readouterr().err
    assert exit_code == 2
    assert "Configuration error" in err