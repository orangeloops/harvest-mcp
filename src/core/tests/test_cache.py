"""Basic coverage for the public in-memory cache."""

import pytest

from core.cache.cache_manager import (
    clear_cache_by_prefix,
    get_cache,
    get_remaining_ttl,
    set_cache_with_ttl,
)


@pytest.mark.unit
async def test_in_memory_cache_stores_expires_and_clears_by_prefix() -> None:
    """Show the minimal cache contract used by public tools."""
    await set_cache_with_ttl("harvest", "users:list", {"ok": True}, 60)

    assert await get_cache("harvest", "users:list") == {"ok": True}
    assert await get_remaining_ttl("harvest", "users:list") > 0

    await clear_cache_by_prefix("harvest", "users")

    assert await get_cache("harvest", "users:list") is None
