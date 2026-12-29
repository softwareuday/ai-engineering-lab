"""Command-line interface for the AI Engineering Toolkit."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from ai_toolkit import __version__
from ai_toolkit.config import AppConfig, load_config
from ai_toolkit.exceptions import ConfigurationError, ToolkitError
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


def main() -> None:
    """Console script entry point."""
    sys.exit(run())