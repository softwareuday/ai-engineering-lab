"""Unit tests for the HttpClient wrapper."""

from __future__ import annotations

from typing import Any

import httpx
import pytest

from ai_toolkit.exceptions import (
    ApiClientError,
    ApiConnectionError,
    ApiHttpError,
    ApiTimeoutError,
)
from ai_toolkit.http_client import HttpClient

BASE = "https://test.example.com"


def _make_client(handler: Any) -> HttpClient:
    transport = httpx.MockTransport(handler)
    httpx_client = httpx.Client(transport=transport)
    return HttpClient(base_url=BASE, timeout=5.0, client=httpx_client)


def test_get_success_returns_parsed_json() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"id": 1, "name": "Alice"})

    http = _make_client(handler)
    result = http.get("/users/1")

    assert result == {"id": 1, "name": "Alice"}


def test_get_passes_query_params() -> None:
    captured: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        return httpx.Response(200, json=[])

    http = _make_client(handler)
    http.get("/posts", params={"userId": 3})

    assert "userId=3" in captured["url"]


def test_post_sends_json_body() -> None:
    captured: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["body"] = request.content.decode("utf-8")
        return httpx.Response(201, json={"id": 101})

    http = _make_client(handler)
    result = http.post("/posts", json={"title": "hello", "body": "world"})

    assert result == {"id": 101}
    assert '"title"' in captured["body"]
    assert '"hello"' in captured["body"]


def test_base_url_join_handles_leading_slash() -> None:
    urls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        urls.append(str(request.url))
        return httpx.Response(200, json={})

    http = _make_client(handler)
    http.get("/users")
    http.get("users")

    assert urls[0] == "https://test.example.com/users"
    assert urls[1] == "https://test.example.com/users"


def test_connection_error_raises_toolkit_exception() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("simulated connection failure", request=request)

    http = _make_client(handler)

    with pytest.raises(ApiConnectionError, match="Cannot connect"):
        http.get("/users")


def test_timeout_raises_toolkit_exception() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("simulated timeout", request=request)

    http = _make_client(handler)

    with pytest.raises(ApiTimeoutError, match="timed out"):
        http.get("/users")


def test_http_404_raises_api_http_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, text="not found")

    http = _make_client(handler)

    with pytest.raises(ApiHttpError) as exc_info:
        http.get("/users/999")

    assert exc_info.value.status_code == 404
    assert exc_info.value.method == "GET"
    assert exc_info.value.path == "/users/999"


def test_http_500_raises_api_http_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, text="server error")

    http = _make_client(handler)

    with pytest.raises(ApiHttpError) as exc_info:
        http.get("/users")

    assert exc_info.value.status_code == 500


def test_non_json_response_raises_api_client_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text="this is not json")

    http = _make_client(handler)

    with pytest.raises(ApiClientError, match="not valid JSON"):
        http.get("/users")


def test_empty_base_url_rejected() -> None:
    with pytest.raises(ValueError, match="base_url is required"):
        HttpClient(base_url="")