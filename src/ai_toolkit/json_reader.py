"""Reads and parses JSON files with actionable error messages."""

from __future__ import annotations

import json
from pathlib import Path

from ai_toolkit.exceptions import JsonFileReadError, JsonSyntaxError


class JsonReader:
    """Loads a JSON file into Python objects.

    Responsibilities:
        - Check the path exists and is a regular file.
        - Decode the file as UTF-8.
        - Parse JSON syntax and surface clear errors.
    """

    def read(self, file_path: Path) -> object:
        """Read and parse a JSON file.

        Args:
            file_path: Path to the JSON file.

        Returns:
            The parsed JSON value (usually a list or dict).

        Raises:
            JsonFileReadError: If the file is missing, not a file, or unreadable.
            JsonSyntaxError: If the content is not valid JSON.
        """
        if not file_path.exists():
            raise JsonFileReadError(f"File not found: {file_path}")
        if not file_path.is_file():
            raise JsonFileReadError(f"Path is not a regular file: {file_path}")

        try:
            with file_path.open("r", encoding="utf-8") as handle:
                return json.load(handle)
        except json.JSONDecodeError as exc:
            raise JsonSyntaxError(
                f"Invalid JSON in {file_path}: {exc.msg} "
                f"(line {exc.lineno}, column {exc.colno})"
            ) from exc
        except PermissionError as exc:
            raise JsonFileReadError(
                f"Permission denied reading {file_path}"
            ) from exc
        except OSError as exc:
            raise JsonFileReadError(
                f"Cannot read {file_path}: {exc}"
            ) from exc