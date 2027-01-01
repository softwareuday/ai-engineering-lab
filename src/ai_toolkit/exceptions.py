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


# ─── Day 3: API client exceptions ─────────────────────────────────────────────

class ApiClientError(ToolkitError):
    """Base class for every API client error."""


class ApiConnectionError(ApiClientError):
    """Raised when a network connection cannot be established."""


class ApiTimeoutError(ApiClientError):
    """Raised when an HTTP request exceeds its configured timeout."""


class ApiHttpError(ApiClientError):
    """Raised when the server responds with an HTTP 4xx/5xx status."""

    def __init__(self, method: str, path: str, status_code: int, detail: str = "") -> None:
        self.method = method
        self.path = path
        self.status_code = status_code
        message = f"HTTP {status_code} from {method} {path}"
        if detail:
            message += f": {detail}"
        super().__init__(message)


class ApiResponseValidationError(ApiClientError):
    """Raised when the response payload does not match the expected schema."""


class ApiRequestValidationError(ApiClientError):
    """Raised when request input fails validation before it is sent."""


class ApiNotFoundError(ApiClientError):
    """Raised when a requested resource does not exist."""