"""Shared pytest fixtures."""

import os
import pytest


@pytest.fixture
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ensure no TOOLKIT_* env vars leak between tests."""
    for key in list(os.environ.keys()):
        if key.startswith("TOOLKIT_"):
            monkeypatch.delenv(key, raising=False)