"""Command-line interface for the AI Engineering Toolkit."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from ai_toolkit import __version__
from ai_toolkit.config import AppConfig, load_config
from ai_toolkit.exceptions import ConfigurationError, ToolkitError
from ai_toolkit.json_engine import JsonEngine
from ai_toolkit.logging_config import configure_logging, get_logger
from ai_toolkit.system_info import SystemInfoService


def build_parser() -> argparse.ArgumentParser:
    """Build the argparse parser."""
    parser = argparse.ArgumentParser(
        prog="ai-toolkit",
        description="AI Engineering Toolkit CLI",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("info", help="Display application version and environment")
    subparsers.add_parser("sysinfo", help="Display system information")
    subparsers.add_parser("config", help="Display active configuration")

    analyze = subparsers.add_parser(
        "analyze-json",
        help="Analyze a JSON dataset and export a structured report",
    )
    analyze.add_argument("file", type=Path, help="Path to the JSON file to analyze")
    analyze.add_argument(
        "--unique-key",
        default="id",
        help="Field used for duplicate detection (default: id)",
    )
    analyze.add_argument(
        "--output",
        type=Path,
        default=Path("report.json"),
        help="Path for the exported report (default: report.json)",
    )
    analyze.add_argument(
        "--records-key",
        default=None,
        help="Optional key wrapping the record list (e.g. 'records')",
    )

    return parser


def run(argv: Sequence[str] | None = None) -> int:
    """Execute the CLI. Returns an exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        config = load_config()
    except ConfigurationError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2

    configure_logging(level=config.log_level)
    logger = get_logger(__name__)
    logger.debug("Configuration loaded: %s", config.model_dump())

    command = args.command or "info"
    try:
        if command == "info":
            _show_info(config)
        elif command == "sysinfo":
            _show_sysinfo()
        elif command == "config":
            _show_config(config)
        elif command == "analyze-json":
            _run_analyze_json(args)
        else:
            parser.print_help()
            return 1
    except ToolkitError as exc:
        logger.error("Command failed: %s", exc)
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


def _show_info(config: AppConfig) -> None:
    print(f"Application: {config.app_name}")
    print(f"Version:     {__version__}")
    print(f"Environment: {config.environment.value}")


def _show_sysinfo() -> None:
    print(SystemInfoService().format_info())


def _show_config(config: AppConfig) -> None:
    for key, value in config.model_dump().items():
        print(f"{key:15} = {value}")


def _run_analyze_json(args: argparse.Namespace) -> None:
    """Run the JSON analysis pipeline and print a summary."""
    logger = get_logger(__name__)
    logger.info("Starting JSON analysis: %s", args.file)

    engine = JsonEngine()
    report = engine.process(
        file_path=args.file,
        unique_key=args.unique_key,
        output_path=args.output,
        records_key=args.records_key,
    )

    print(f"Analyzed:          {report.source_file}")
    print(f"Total records:     {report.total_records}")
    print(f"Unique records:    {report.unique_records}")
    print(f"Duplicate records: {report.duplicate_records}")
    if report.missing_unique_key_indices:
        print(
            f"Records missing unique key '{report.unique_key}': "
            f"{len(report.missing_unique_key_indices)}"
        )
    print(f"Report written to: {args.output}")

    logger.info("Analysis complete — %d records, %d duplicates",
                report.total_records, report.duplicate_records)


def main() -> None:
    """Console script entry point."""
    sys.exit(run())