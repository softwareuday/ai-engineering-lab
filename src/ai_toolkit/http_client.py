"""Thin, testable HTTP client wrapper around httpx."""

from __future__ import annotations

import time
from typing import Any

import httpx

from ai_toolkit.exceptions import (
    ApiClientError,
    ApiConnectionError,
    ApiHttpError,
    ApiTimeoutError,
)
from ai_toolkit.logging_config import get_logger

_logger = get_logger(__name__)


class HttpClient:
    """A minimal JSON-over-HTTP client."""

    def __init__(
        self,
        base_url: str,
        timeout: float = 10.0,
        client: httpx.Client | None = None,
    ) -> None:
        if not base_url:
            raise ValueError("base_url is required")

        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

        if client is None:
            self._client = httpx.Client(timeout=timeout)
            self._owns_client = True
        else:
            self._client = client
            self._owns_client = False

    def close(self) -> None:
        """Close the underlying httpx client if we own it."""
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> "HttpClient":
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        """Send a GET request and return the parsed JSON body."""
        return self._request("GET", path, params=params)

    def post(self, path: str, json: dict[str, Any] | None = None) -> Any:
        """Send a POST request with a JSON body and return parsed JSON."""
        return self._request("POST", path, json=json)

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> Any:
        url = self._build_url(path)
        _logger.debug("HTTP %s %s params=%s", method, url, params)

        started = time.monotonic()

        try:
            response = self._client.request(
                method,
                url,
                params=params,
                json=json,
                timeout=self._timeout,
            )
        except httpx.TimeoutException as exc:
            elapsed = time.monotonic() - started
            _logger.error("HTTP %s %s timed out after %.2fs", method, url, elapsed)
            raise ApiTimeoutError(
                f"{method} {path} timed out after {self._timeout}s"
            ) from exc
        except httpx.ConnectError as exc:
            _logger.error("HTTP %s %s connection error: %s", method, url, exc)
            raise ApiConnectionError(
                f"Cannot connect to {self._base_url}: {exc}"
            ) from exc
        except httpx.HTTPError as exc:
            _logger.error("HTTP %s %s transport error: %s", method, url, exc)
            raise ApiClientError(
                f"HTTP transport error for {method} {path}: {exc}"
            ) from exc

        elapsed = time.monotonic() - started

        if response.status_code >= 400:
            _logger.warning(
                "HTTP %s %s -> %d (%.2fs)", method, url, response.status_code, elapsed
            )
            detail = response.text[:200].strip() or response.reason_phrase
            raise ApiHttpError(method, path, response.status_code, detail)

        _logger.info(
            "HTTP %s %s -> %d (%.2fs)", method, url, response.status_code, elapsed
        )

        try:
            return response.json()
        except ValueError as exc:
            raise ApiClientError(
                f"Response from {method} {path} is not valid JSON"
            ) from exc

    def _build_url(self, path: str) -> str:
        if path.startswith("http://") or path.startswith("https://"):
            return path
        if path.startswith("/"):
            return self._base_url + path
        return f"{self._base_url}/{path}"