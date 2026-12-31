"""Custom exception hierarchy for the AI Engineering Toolkit."""

from __future__ import annotations


class ToolkitError(Exception):
    """Base class for every toolkit error."""


class ConfigurationError(ToolkitError):
    """Raised when configuration is missing or invalid."""


class SystemInfoError(ToolkitError):
    """Raised when system information cannot be retrieved."""


# ─── Day 2: JSON engine exceptions ────────────────────────────────────────────

class JsonEngineError(ToolkitError):
    """Base class for every JSON processing engine error."""


class JsonFileReadError(JsonEngineError):
    """Raised when a JSON file cannot be opened or read."""


class JsonSyntaxError(JsonEngineError):
    """Raised when a file is not valid JSON."""


class JsonStructureError(JsonEngineError):
    """Raised when parsed JSON does not have the expected record structure."""


class ReportExportError(JsonEngineError):
    """Raised when the analysis report cannot be written to disk."""