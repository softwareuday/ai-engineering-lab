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

# Add to imports at the top of test_cli.py:
import json
from pathlib import Path


def test_run_analyze_json_command(
    clean_env: None,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys,
) -> None:
    monkeypatch.setenv("TOOLKIT_LOG_LEVEL", "INFO")

    data_file = tmp_path / "data.json"
    data_file.write_text(
        json.dumps([{"id": 1}, {"id": 2}, {"id": 2}]),
        encoding="utf-8",
    )
    output_file = tmp_path / "report.json"

    exit_code = run(
        ["analyze-json", str(data_file), "--unique-key", "id", "--output", str(output_file)]
    )
    out = capsys.readouterr().out

    assert exit_code == 0
    assert "Total records:" in out
    assert "Duplicate records:" in out
    assert output_file.exists()


def test_run_analyze_json_missing_file(
    clean_env: None,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys,
) -> None:
    monkeypatch.setenv("TOOLKIT_LOG_LEVEL", "INFO")

    exit_code = run(["analyze-json", str(tmp_path / "missing.json")])
    err = capsys.readouterr().err

    assert exit_code == 1
    assert "File not found" in err