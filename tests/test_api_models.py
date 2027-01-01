"""Unit tests for the Pydantic API models."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from ai_toolkit.api_models import Address, Company, CreatePostRequest, Geo, Post, User

VALID_USER = {
    "id": 1,
    "name": "Leanne Graham",
    "username": "Bret",
    "email": "Sincere@april.biz",
    "phone": "1-770-736-8031 x56442",
    "website": "hildegard.org",
    "address": {
        "street": "Kulas Light",
        "suite": "Apt. 556",
        "city": "Gwenborough",
        "zipcode": "92998-3874",
        "geo": {"lat": "-37.3159", "lng": "81.1496"},
    },
    "company": {
        "name": "Romaguera-Crona",
        "catchPhrase": "Multi-layered client-server neural-net",
        "bs": "harness real-time e-markets",
    },
}


def test_user_valid_payload() -> None:
    user = User.model_validate(VALID_USER)
    assert user.id == 1
    assert user.name == "Leanne Graham"
    assert user.address.city == "Gwenborough"
    assert user.address.geo.lat == "-37.3159"
    assert user.company.name == "Romaguera-Crona"


def test_user_extra_fields_are_ignored() -> None:
    payload = {**VALID_USER, "extra_field": "should be dropped"}
    user = User.model_validate(payload)
    assert user.id == 1


def test_user_missing_required_field_raises() -> None:
    payload = {k: v for k, v in VALID_USER.items() if k != "email"}
    with pytest.raises(ValidationError):
        User.model_validate(payload)


def test_address_requires_nested_geo() -> None:
    payload = {
        "street": "x",
        "suite": "y",
        "city": "z",
        "zipcode": "00000",
    }
    with pytest.raises(ValidationError):
        Address.model_validate(payload)


def test_geo_requires_lat_lng() -> None:
    with pytest.raises(ValidationError):
        Geo.model_validate({"lat": "-37.3159"})


def test_company_valid() -> None:
    company = Company.model_validate(
        {"name": "X", "catchPhrase": "Y", "bs": "Z"}
    )
    assert company.name == "X"


def test_post_valid() -> None:
    post = Post.model_validate({"id": 1, "userId": 1, "title": "t", "body": "b"})
    assert post.id == 1
    assert post.userId == 1


def test_create_post_request_valid() -> None:
    req = CreatePostRequest(userId=1, title="Hello", body="World")
    assert req.userId == 1
    assert req.model_dump() == {"userId": 1, "title": "Hello", "body": "World"}


def test_create_post_request_rejects_zero_user_id() -> None:
    with pytest.raises(ValidationError):
        CreatePostRequest(userId=0, title="x", body="y")


def test_create_post_request_rejects_empty_title() -> None:
    with pytest.raises(ValidationError):
        CreatePostRequest(userId=1, title="", body="y")


def test_create_post_request_rejects_empty_body() -> None:
    with pytest.raises(ValidationError):
        CreatePostRequest(userId=1, title="x", body="")


def test_create_post_request_forbids_extra_fields() -> None:
    with pytest.raises(ValidationError):
        CreatePostRequest(userId=1, title="x", body="y", unexpected="nope")