"""Cache helpers for the Harvest users list."""

from typing import Any

from core.cache.cache_manager import (
    DEFAULT_TTL,
    clear_cache,
    get_cache,
    is_cached,
    set_cache_with_ttl,
)
from harvest.cache.provider import PROVIDER_ID

_CACHE_KEY = "users:list"


async def get_cached_users(
    is_active: bool | None = None,
) -> list[dict[str, Any]] | None:
    """Return users from cache with optional active-status filtering.

    Returns:
        Filtered list of users, or ``None`` if not cached.
    """
    if not await is_cached(PROVIDER_ID, _CACHE_KEY):
        return None

    users = await get_cache(PROVIDER_ID, _CACHE_KEY) or []
    if is_active is None:
        return users

    return [user for user in users if user.get("is_active") is is_active]


async def set_cached_users(data: list[dict[str, Any]]) -> None:
    """Store the full users list in cache."""
    await set_cache_with_ttl(PROVIDER_ID, _CACHE_KEY, data, DEFAULT_TTL)


async def clear_users_cache() -> None:
    """Clear the cached users list."""
    await clear_cache(PROVIDER_ID, _CACHE_KEY)
