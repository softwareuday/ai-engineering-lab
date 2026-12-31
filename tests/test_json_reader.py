"""Tests for the JSON file reader."""

from __future__ import annotations

from pathlib import Path

import pytest

from ai_toolkit.exceptions import JsonFileReadError, JsonSyntaxError
from ai_toolkit.json_reader import JsonReader


def test_read_valid_json_array(tmp_path: Path) -> None:
    file = tmp_path / "data.json"
    file.write_text('[{"id": 1}, {"id": 2}]', encoding="utf-8")

    result = JsonReader().read(file)

    assert result == [{"id": 1}, {"id": 2}]


def test_read_valid_json_object(tmp_path: Path) -> None:
    file = tmp_path / "data.json"
    file.write_text('{"records": [{"id": 1}]}', encoding="utf-8")

    result = JsonReader().read(file)

    assert result == {"records": [{"id": 1}]}


def test_read_missing_file_raises(tmp_path: Path) -> None:
    missing = tmp_path / "does_not_exist.json"

    with pytest.raises(JsonFileReadError, match="File not found"):
        JsonReader().read(missing)


def test_read_directory_raises(tmp_path: Path) -> None:
    with pytest.raises(JsonFileReadError, match="not a regular file"):
        JsonReader().read(tmp_path)


def test_read_invalid_json_raises(tmp_path: Path) -> None:
    file = tmp_path / "broken.json"
    file.write_text("{not valid json", encoding="utf-8")

    with pytest.raises(JsonSyntaxError) as exc_info:
        JsonReader().read(file)

    message = str(exc_info.value)
    assert "Invalid JSON" in message
    assert "line" in message
    assert "column" in message


def test_read_handles_utf8_content(tmp_path: Path) -> None:
    file = tmp_path / "unicode.json"
    file.write_text('[{"name": "José"}]', encoding="utf-8")

    result = JsonReader().read(file)

    assert result == [{"name": "José"}]