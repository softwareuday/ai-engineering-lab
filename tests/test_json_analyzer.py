"""Tests for the record analyzer."""

from __future__ import annotations

from ai_toolkit.json_analyzer import JsonAnalyzer


def test_empty_records_produces_zero_report() -> None:
    report = JsonAnalyzer().analyze([], unique_key="id", source_file="test.json")

    assert report.total_records == 0
    assert report.unique_records == 0
    assert report.duplicate_records == 0
    assert report.missing_fields == {}
    assert report.null_values == {}
    assert report.empty_values == {}
    assert report.duplicate_key_values == []
    assert report.missing_unique_key_indices == []


def test_no_duplicates() -> None:
    records = [{"id": 1, "name": "A"}, {"id": 2, "name": "B"}]
    report = JsonAnalyzer().analyze(records, unique_key="id", source_file="f.json")

    assert report.total_records == 2
    assert report.unique_records == 2
    assert report.duplicate_records == 0
    assert report.duplicate_key_values == []


def test_duplicates_detected_and_counted() -> None:
    records = [
        {"id": 1, "name": "A"},
        {"id": 1, "name": "A2"},
        {"id": 2, "name": "B"},
    ]
    report = JsonAnalyzer().analyze(records, unique_key="id", source_file="f.json")

    assert report.total_records == 3
    assert report.unique_records == 2
    assert report.duplicate_records == 1
    assert report.duplicate_key_values == ["1"]


def test_missing_fields_counted() -> None:
    records = [{"id": 1, "age": 30}, {"id": 2}]
    report = JsonAnalyzer().analyze(records, unique_key="id", source_file="f.json")

    assert report.missing_fields == {"age": 1}


def test_null_values_counted() -> None:
    records = [{"id": 1, "email": None}, {"id": 2, "email": "x@y.com"}]
    report = JsonAnalyzer().analyze(records, unique_key="id", source_file="f.json")

    assert report.null_values == {"email": 1}


def test_empty_strings_lists_and_dicts_counted() -> None:
    records = [
        {"id": 1, "name": "", "tags": [], "meta": {}},
        {"id": 2, "name": "Bob", "tags": ["x"], "meta": {"k": "v"}},
    ]
    report = JsonAnalyzer().analyze(records, unique_key="id", source_file="f.json")

    assert report.empty_values == {"name": 1, "tags": 1, "meta": 1}


def test_zero_and_false_are_not_empty() -> None:
    records = [{"id": 1, "count": 0, "flag": False}]
    report = JsonAnalyzer().analyze(records, unique_key="id", source_file="f.json")

    assert report.empty_values == {}
    assert report.null_values == {}


def test_missing_unique_key_indices() -> None:
    records = [{"id": 1}, {"name": "no-id"}, {"id": None}]
    report = JsonAnalyzer().analyze(records, unique_key="id", source_file="f.json")

    assert report.missing_unique_key_indices == [1, 2]
    assert report.unique_records == 1


def test_unique_key_normalises_mixed_types() -> None:
    records = [{"id": 1}, {"id": "1"}]
    report = JsonAnalyzer().analyze(records, unique_key="id", source_file="f.json")

    assert report.unique_records == 1
    assert report.duplicate_records == 1
    assert report.duplicate_key_values == ["1"]