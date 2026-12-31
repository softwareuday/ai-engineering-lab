"""Tests for the report exporter."""

from __future__ import annotations

import json
from pathlib import Path

from ai_toolkit.json_analyzer import AnalysisReport
from ai_toolkit.report_generator import ReportGenerator


def _sample_report() -> AnalysisReport:
    return AnalysisReport(
        source_file="data.json",
        unique_key="id",
        total_records=3,
        unique_records=2,
        duplicate_records=1,
        duplicate_key_values=["1"],
        missing_unique_key_indices=[],
        missing_fields={"age": 1},
        null_values={"email": 1},
        empty_values={"name": 1},
    )


def test_export_writes_valid_json(tmp_path: Path) -> None:
    output = tmp_path / "report.json"
    ReportGenerator().export(_sample_report(), output)

    assert output.exists()
    payload = json.loads(output.read_text(encoding="utf-8"))
    assert payload["total_records"] == 3
    assert payload["duplicate_records"] == 1
    assert payload["duplicate_key_values"] == ["1"]


def test_export_creates_parent_directories(tmp_path: Path) -> None:
    output = tmp_path / "nested" / "deep" / "report.json"
    ReportGenerator().export(_sample_report(), output)

    assert output.exists()
    assert output.parent.is_dir()


def test_export_overwrites_existing_file(tmp_path: Path) -> None:
    output = tmp_path / "report.json"
    output.write_text("stale content", encoding="utf-8")

    ReportGenerator().export(_sample_report(), output)

    payload = json.loads(output.read_text(encoding="utf-8"))
    assert payload["source_file"] == "data.json"