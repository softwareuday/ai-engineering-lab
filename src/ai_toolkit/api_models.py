"""Pydantic models for JSONPlaceholder API responses."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class Geo(BaseModel):
    model_config = ConfigDict(extra="ignore")

    lat: str
    lng: str


class Address(BaseModel):
    model_config = ConfigDict(extra="ignore")

    street: str
    suite: str
    city: str
    zipcode: str
    geo: Geo


class Company(BaseModel):
    model_config = ConfigDict(extra="ignore")

    name: str
    catchPhrase: str
    bs: str


class User(BaseModel):
    """A JSONPlaceholder user resource."""

    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    username: str
    email: str
    phone: str
    website: str
    address: Address
    company: Company


class Post(BaseModel):
    """A JSONPlaceholder post resource."""

    model_config = ConfigDict(extra="ignore")

    id: int
    userId: int
    title: str
    body: str


class CreatePostRequest(BaseModel):
    """Request payload for POST /posts."""

    model_config = ConfigDict(extra="forbid")

    userId: int = Field(gt=0)
    title: str = Field(min_length=1)
    body: str = Field(min_length=1)