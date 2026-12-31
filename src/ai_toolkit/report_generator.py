"""Exports an AnalysisReport to a JSON file."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from ai_toolkit.exceptions import ReportExportError
from ai_toolkit.json_analyzer import AnalysisReport


class ReportGenerator:
    """Writes an AnalysisReport to disk as formatted JSON."""

    def export(self, report: AnalysisReport, output_path: Path) -> None:
        """Export the report to ``output_path``.

        Creates parent directories if needed and overwrites any existing file.

        Raises:
            ReportExportError: If the output directory cannot be created or
                the file cannot be written.
        """
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise ReportExportError(
                f"Cannot create output directory {output_path.parent}: {exc}"
            ) from exc

        payload = asdict(report)

        try:
            with output_path.open("w", encoding="utf-8") as handle:
                json.dump(payload, handle, indent=2, ensure_ascii=False)
                handle.write("\n")
        except OSError as exc:
            raise ReportExportError(
                f"Cannot write report to {output_path}: {exc}"
            ) from exc