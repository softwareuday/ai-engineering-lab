"""Integration tests that hit the real JSONPlaceholder API.

These are skipped by default. Run with:

    pytest -m integration

They require internet access and may be rate-limited by the provider.
"""

from __future__ import annotations

import pytest

from ai_toolkit.http_client import HttpClient
from ai_toolkit.jsonplaceholder_client import JsonPlaceholderClient

pytestmark = pytest.mark.integration

BASE = "https://jsonplaceholder.typicode.com"


def _live_client() -> JsonPlaceholderClient:
    http = HttpClient(base_url=BASE, timeout=15.0)
    return JsonPlaceholderClient(http)


def test_live_get_users_returns_ten_users() -> None:
    client = _live_client()
    try:
        users = client.get_users()
    finally:
        client._http.close()  # type: ignore[attr-defined]

    assert len(users) == 10
    assert all(user.id >= 1 for user in users)


def test_live_get_user_1_exists() -> None:
    client = _live_client()
    try:
        user = client.get_user(1)
    finally:
        client._http.close()  # type: ignore[attr-defined]

    assert user.id == 1
    assert user.name


def test_live_get_posts_by_user_1() -> None:
    client = _live_client()
    try:
        posts = client.get_posts_by_user(1)
    finally:
        client._http.close()  # type: ignore[attr-defined]

    assert len(posts) >= 1
    assert all(post.userId == 1 for post in posts)