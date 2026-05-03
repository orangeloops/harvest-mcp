"""Shared pytest fixtures for the public unit suite."""

from __future__ import annotations

import os
from collections.abc import AsyncGenerator, Generator

import pytest


@pytest.fixture(scope="session", autouse=True)
def _test_env() -> Generator[None, None, None]:
    """Seed deterministic local credentials for offline tests."""
    os.environ.setdefault("HARVEST_ACCOUNT_ID", "test-account")
    os.environ.setdefault("HARVEST_ACCESS_TOKEN", "test-token")
    yield


@pytest.fixture(autouse=True)
async def clean_cache() -> AsyncGenerator[None, None]:
    """Clear the in-memory cache around each test."""
    from core.cache.cache_manager import _STORE

    _STORE.clear()
    yield
    _STORE.clear()


@pytest.fixture(autouse=True)
async def cleanup_http_client() -> AsyncGenerator[None, None]:
    """Close managed httpx clients after each test."""
    import contextlib

    yield

    from core.http_client import close_http_clients

    with contextlib.suppress(Exception):
        await close_http_clients()
