"""Tests for the JSON structure validator."""

from __future__ import annotations

import pytest

from ai_toolkit.exceptions import JsonStructureError
from ai_toolkit.json_validator import JsonValidator


def test_valid_list_of_dicts() -> None:
    records = JsonValidator().validate([{"id": 1}, {"id": 2}])
    assert records == [{"id": 1}, {"id": 2}]


def test_empty_list_is_valid() -> None:
    assert JsonValidator().validate([]) == []


def test_valid_object_with_records_key() -> None:
    payload = {"records": [{"id": 1}, {"id": 2}]}
    result = JsonValidator().validate(payload, records_key="records")
    assert result == [{"id": 1}, {"id": 2}]


def test_object_without_records_key_raises() -> None:
    payload = {"data": [{"id": 1}]}
    with pytest.raises(JsonStructureError, match="Missing required key 'records'"):
        JsonValidator().validate(payload, records_key="records")


def test_records_key_on_non_object_raises() -> None:
    with pytest.raises(JsonStructureError, match="Expected a JSON object"):
        JsonValidator().validate([{"id": 1}], records_key="records")


def test_top_level_not_a_list_raises() -> None:
    with pytest.raises(JsonStructureError, match="Expected a JSON array"):
        JsonValidator().validate({"id": 1})


def test_record_not_an_object_raises() -> None:
    with pytest.raises(JsonStructureError, match="Record at index 1"):
        JsonValidator().validate([{"id": 1}, "not-an-object"])