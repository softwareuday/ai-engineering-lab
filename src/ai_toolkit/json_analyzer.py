"""Analyzes a list of records for missing values, nulls, empties and duplicates."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _utc_now_iso() -> str:
    """Return the current UTC time as an ISO-8601 'Z' string."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _is_empty(value: Any) -> bool:
    """Return True for empty-string, empty-list and empty-dict values.

    ``None``, ``0`` and ``False`` are *not* considered empty.
    """
    if isinstance(value, str):
        return value == ""
    if isinstance(value, (list, dict)):
        return len(value) == 0
    return False


@dataclass(frozen=True)
class AnalysisReport:
    """Immutable snapshot of a dataset analysis."""

    source_file: str
    unique_key: str
    total_records: int
    unique_records: int
    duplicate_records: int
    duplicate_key_values: list[str] = field(default_factory=list)
    missing_unique_key_indices: list[int] = field(default_factory=list)
    missing_fields: dict[str, int] = field(default_factory=dict)
    null_values: dict[str, int] = field(default_factory=dict)
    empty_values: dict[str, int] = field(default_factory=dict)
    generated_at: str = field(default_factory=_utc_now_iso)


class JsonAnalyzer:
    """Computes structural statistics over a list of record dicts."""

    def analyze(
        self,
        records: list[dict[str, Any]],
        unique_key: str,
        source_file: Path | str,
    ) -> AnalysisReport:
        """Produce an AnalysisReport for the given records."""
        if not records:
            return AnalysisReport(
                source_file=str(source_file),
                unique_key=unique_key,
                total_records=0,
                unique_records=0,
                duplicate_records=0,
            )

        missing_fields, null_values, empty_values = self._field_stats(records)
        duplicate_key_values, missing_unique_indices, unique_records, duplicate_records = (
            self._duplicate_stats(records, unique_key)
        )

        return AnalysisReport(
            source_file=str(source_file),
            unique_key=unique_key,
            total_records=len(records),
            unique_records=unique_records,
            duplicate_records=duplicate_records,
            duplicate_key_values=duplicate_key_values,
            missing_unique_key_indices=missing_unique_indices,
            missing_fields=missing_fields,
            null_values=null_values,
            empty_values=empty_values,
        )

    def _field_stats(
        self,
        records: list[dict[str, Any]],
    ) -> tuple[dict[str, int], dict[str, int], dict[str, int]]:
        """Count missing, null and empty values per field."""
        all_keys: set[str] = set()
        for record in records:
            all_keys.update(record.keys())

        missing_fields: dict[str, int] = {}
        null_values: dict[str, int] = {}
        empty_values: dict[str, int] = {}

        for key in all_keys:
            missing = sum(1 for r in records if key not in r)
            if missing:
                missing_fields[key] = missing

            nulls = sum(1 for r in records if key in r and r[key] is None)
            if nulls:
                null_values[key] = nulls

            empties = sum(1 for r in records if key in r and _is_empty(r[key]))
            if empties:
                empty_values[key] = empties

        return missing_fields, null_values, empty_values

    def _duplicate_stats(
        self,
        records: list[dict[str, Any]],
        unique_key: str,
    ) -> tuple[list[str], list[int], int, int]:
        """Count unique and duplicate values of ``unique_key``."""
        counts: dict[str, int] = {}
        missing_indices: list[int] = []

        for index, record in enumerate(records):
            if unique_key not in record or record[unique_key] is None:
                missing_indices.append(index)
                continue
            key_value = str(record[unique_key])
            counts[key_value] = counts.get(key_value, 0) + 1

        duplicate_key_values = sorted(k for k, c in counts.items() if c > 1)
        unique_records = len(counts)
        duplicate_records = sum(c - 1 for c in counts.values() if c > 1)

        return duplicate_key_values, missing_indices, unique_records, duplicate_records