"""Custom exception hierarchy for the AI Engineering Toolkit."""

from __future__ import annotations


class ToolkitError(Exception):
    """Base class for every toolkit error."""


class ConfigurationError(ToolkitError):
    """Raised when configuration is missing or invalid."""


class SystemInfoError(ToolkitError):
    """Raised when system information cannot be retrieved."""