"""Integration tests for the full JSON engine pipeline."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ai_toolkit.exceptions import JsonFileReadError, JsonStructureError, JsonSyntaxError
from ai_toolkit.json_engine import JsonEngine


def _write(path: Path, content: str) -> Path:
    path.write_text(content, encoding="utf-8")
    return path


def test_end_to_end_pipeline(tmp_path: Path) -> None:
    data_file = _write(
        tmp_path / "data.json",
        json.dumps(
            [
                {"id": 1, "name": "Alice", "email": "a@x.com"},
                {"id": 2, "name": "Bob", "email": None},
                {"id": 2, "name": "Bob", "email": "b@x.com"},
                {"id": 3, "name": ""},
            ]
        ),
    )
    output_file = tmp_path / "report.json"

    report = JsonEngine().process(
        file_path=data_file,
        unique_key="id",
        output_path=output_file,
    )

    assert report.total_records == 4
    assert report.unique_records == 3
    assert report.duplicate_records == 1
    assert report.duplicate_key_values == ["2"]
    assert report.null_values == {"email": 1}
    assert report.empty_values == {"name": 1}
    assert report.missing_fields == {"email": 1}

    payload = json.loads(output_file.read_text(encoding="utf-8"))
    assert payload["total_records"] == 4
    assert payload["duplicate_records"] == 1


def test_end_to_end_with_records_key(tmp_path: Path) -> None:
    data_file = _write(
        tmp_path / "wrapped.json",
        json.dumps({"records": [{"id": 1}, {"id": 2}]}),
    )
    output_file = tmp_path / "out.json"

    report = JsonEngine().process(
        file_path=data_file,
        unique_key="id",
        output_path=output_file,
        records_key="records",
    )

    assert report.total_records == 2
    assert report.unique_records == 2


def test_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(JsonFileReadError):
        JsonEngine().process(
            file_path=tmp_path / "nope.json",
            output_path=tmp_path / "out.json",
        )


def test_invalid_syntax_raises(tmp_path: Path) -> None:
    data_file = _write(tmp_path / "bad.json", "not json at all")
    with pytest.raises(JsonSyntaxError):
        JsonEngine().process(
            file_path=data_file,
            output_path=tmp_path / "out.json",
        )


def test_invalid_structure_raises(tmp_path: Path) -> None:
    data_file = _write(tmp_path / "wrong.json", '{"not": "a list"}')
    with pytest.raises(JsonStructureError):
        JsonEngine().process(
            file_path=data_file,
            output_path=tmp_path / "out.json",
        )


def test_report_not_written_when_upstream_fails(tmp_path: Path) -> None:
    data_file = _write(tmp_path / "bad.json", "not json")
    output_file = tmp_path / "should_not_exist.json"

    with pytest.raises(JsonSyntaxError):
        JsonEngine().process(file_path=data_file, output_path=output_file)

    assert not output_file.exists()