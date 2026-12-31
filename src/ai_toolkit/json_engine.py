"""Orchestrates the JSON processing pipeline."""

from __future__ import annotations

from pathlib import Path

from ai_toolkit.json_analyzer import AnalysisReport, JsonAnalyzer
from ai_toolkit.json_reader import JsonReader
from ai_toolkit.json_validator import JsonValidator
from ai_toolkit.report_generator import ReportGenerator


class JsonEngine:
    """Runs read → validate → analyze → export in one call.

    All four stages are injected, so tests can substitute any of them with
    a fake. Production code uses the defaults.
    """

    def __init__(
        self,
        reader: JsonReader | None = None,
        validator: JsonValidator | None = None,
        analyzer: JsonAnalyzer | None = None,
        reporter: ReportGenerator | None = None,
    ) -> None:
        self._reader = reader or JsonReader()
        self._validator = validator or JsonValidator()
        self._analyzer = analyzer or JsonAnalyzer()
        self._reporter = reporter or ReportGenerator()

    def process(
        self,
        file_path: Path,
        unique_key: str = "id",
        output_path: Path = Path("report.json"),
        records_key: str | None = None,
    ) -> AnalysisReport:
        """Run the full pipeline.

        Args:
            file_path: JSON file to analyze.
            unique_key: Field name for duplicate detection.
            output_path: Where to write the JSON report.
            records_key: Optional wrapper key for the record list.

        Returns:
            The AnalysisReport. It is *also* written to ``output_path``.
        """
        raw = self._reader.read(file_path)
        records = self._validator.validate(raw, records_key=records_key)
        report = self._analyzer.analyze(
            records,
            unique_key=unique_key,
            source_file=file_path,
        )
        self._reporter.export(report, output_path)
        return report