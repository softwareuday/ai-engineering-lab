"""JSONPlaceholder API client built on top of HttpClient."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ValidationError

from ai_toolkit.api_models import CreatePostRequest, Post, User
from ai_toolkit.exceptions import (
    ApiNotFoundError,
    ApiRequestValidationError,
    ApiResponseValidationError,
)
from ai_toolkit.http_client import HttpClient
from ai_toolkit.logging_config import get_logger

_logger = get_logger(__name__)


class JsonPlaceholderClient:
    """Business-level client for https://jsonplaceholder.typicode.com."""

    def __init__(self, http_client: HttpClient) -> None:
        self._http = http_client

    def get_users(self) -> list[User]:
        """Return every user."""
        _logger.debug("Fetching all users")
        data = self._http.get("/users")
        return self._parse_list(data, User, "users")

    def get_user(self, user_id: int) -> User:
        """Return a single user."""
        if user_id < 1:
            raise ApiRequestValidationError(f"user_id must be positive, got {user_id}")

        _logger.debug("Fetching user %d", user_id)
        data = self._http.get(f"/users/{user_id}")

        if data == {} or data == [] or data is None:
            raise ApiNotFoundError(f"User {user_id} not found")

        return self._parse_object(data, User, f"user {user_id}")

    def get_posts(self) -> list[Post]:
        """Return every post."""
        _logger.debug("Fetching all posts")
        data = self._http.get("/posts")
        return self._parse_list(data, Post, "posts")

    def get_posts_by_user(self, user_id: int) -> list[Post]:
        """Return all posts belonging to user_id."""
        if user_id < 1:
            raise ApiRequestValidationError(f"user_id must be positive, got {user_id}")

        _logger.debug("Fetching posts for user %d", user_id)
        data = self._http.get("/posts", params={"userId": user_id})
        return self._parse_list(data, Post, f"posts for user {user_id}")

    def create_post(self, user_id: int, title: str, body: str) -> Post:
        """Create a new post. Returns the server-echoed resource."""
        try:
            payload = CreatePostRequest(userId=user_id, title=title, body=body)
        except ValidationError as exc:
            raise ApiRequestValidationError(
                f"Invalid post payload: {exc}"
            ) from exc

        _logger.debug("Creating post for user %d", user_id)
        data = self._http.post("/posts", json=payload.model_dump())
        return self._parse_object(data, Post, "created post")

    def _parse_object(self, data: Any, model: type[BaseModel], label: str) -> Any:
        try:
            return model.model_validate(data)
        except ValidationError as exc:
            _logger.error("Response validation failed for %s: %s", label, exc)
            raise ApiResponseValidationError(
                f"Invalid response payload for {label}: {exc}"
            ) from exc

    def _parse_list(self, data: Any, model: type[BaseModel], label: str) -> list[Any]:
        if not isinstance(data, list):
            raise ApiResponseValidationError(
                f"Expected a list for {label}, got {type(data).__name__}"
            )
        parsed: list[Any] = []
        for index, item in enumerate(data):
            try:
                parsed.append(model.model_validate(item))
            except ValidationError as exc:
                _logger.error(
                    "Response validation failed for %s[%d]: %s", label, index, exc
                )
                raise ApiResponseValidationError(
                    f"Invalid response payload for {label}[{index}]: {exc}"
                ) from exc
        return parsed