"""Unit tests for the JSONPlaceholderClient (mocked HTTP)."""

from __future__ import annotations

from typing import Any

import httpx
import pytest

from ai_toolkit.exceptions import (
    ApiNotFoundError,
    ApiRequestValidationError,
    ApiResponseValidationError,
)
from ai_toolkit.http_client import HttpClient
from ai_toolkit.jsonplaceholder_client import JsonPlaceholderClient

BASE = "https://jsonplaceholder.typicode.com"


def _make_client(handler: Any) -> JsonPlaceholderClient:
    transport = httpx.MockTransport(handler)
    httpx_client = httpx.Client(transport=transport)
    http = HttpClient(base_url=BASE, timeout=5.0, client=httpx_client)
    return JsonPlaceholderClient(http)


def _user_payload(user_id: int = 1) -> dict[str, Any]:
    return {
        "id": user_id,
        "name": "Alice",
        "username": "alice",
        "email": "alice@example.com",
        "phone": "123",
        "website": "alice.example.com",
        "address": {
            "street": "1 Main St",
            "suite": "Apt 1",
            "city": "Metropolis",
            "zipcode": "00000",
            "geo": {"lat": "0", "lng": "0"},
        },
        "company": {"name": "ACME", "catchPhrase": "x", "bs": "y"},
    }


def _post_payload(post_id: int = 1, user_id: int = 1) -> dict[str, Any]:
    return {
        "id": post_id,
        "userId": user_id,
        "title": "A post",
        "body": "Some content",
    }


def test_get_users_success() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/users"
        return httpx.Response(200, json=[_user_payload(1), _user_payload(2)])

    users = _make_client(handler).get_users()
    assert len(users) == 2
    assert users[0].id == 1
    assert users[1].id == 2


def test_get_users_rejects_non_list_response() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"unexpected": "object"})

    with pytest.raises(ApiResponseValidationError, match="Expected a list"):
        _make_client(handler).get_users()


def test_get_users_rejects_malformed_item() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=[_user_payload(1), {"id": 2}])

    with pytest.raises(ApiResponseValidationError, match=r"users\[1\]"):
        _make_client(handler).get_users()


def test_get_user_success() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/users/1"
        return httpx.Response(200, json=_user_payload(1))

    user = _make_client(handler).get_user(1)
    assert user.id == 1
    assert user.name == "Alice"


def test_get_user_not_found_when_empty_object() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={})

    with pytest.raises(ApiNotFoundError, match="User 99 not found"):
        _make_client(handler).get_user(99)


def test_get_user_rejects_zero_or_negative_id() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("handler should not be called")

    client = _make_client(handler)
    with pytest.raises(ApiRequestValidationError, match="must be positive"):
        client.get_user(0)
    with pytest.raises(ApiRequestValidationError, match="must be positive"):
        client.get_user(-1)


def test_get_posts_success() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/posts"
        return httpx.Response(200, json=[_post_payload(1), _post_payload(2)])

    posts = _make_client(handler).get_posts()
    assert len(posts) == 2
    assert posts[0].id == 1


def test_get_posts_by_user_sends_query_param() -> None:
    captured: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        return httpx.Response(200, json=[_post_payload(1, user_id=7)])

    posts = _make_client(handler).get_posts_by_user(7)
    assert "userId=7" in captured["url"]
    assert posts[0].userId == 7


def test_get_posts_by_user_rejects_zero_user_id() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("handler should not be called")

    with pytest.raises(ApiRequestValidationError):
        _make_client(handler).get_posts_by_user(0)


def test_create_post_success() -> None:
    captured: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.url.path == "/posts"
        captured["body"] = request.content.decode("utf-8")
        return httpx.Response(
            201,
            json={"id": 101, "userId": 3, "title": "Hi", "body": "There"},
        )

    post = _make_client(handler).create_post(user_id=3, title="Hi", body="There")
    assert post.id == 101
    assert post.userId == 3
    assert '"userId": 3' in captured["body"] or '"userId":3' in captured["body"]


def test_create_post_rejects_empty_title() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("handler should not be called")

    with pytest.raises(ApiRequestValidationError):
        _make_client(handler).create_post(user_id=1, title="", body="hello")


def test_create_post_rejects_zero_user_id() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("handler should not be called")

    with pytest.raises(ApiRequestValidationError):
        _make_client(handler).create_post(user_id=0, title="hi", body="hello")