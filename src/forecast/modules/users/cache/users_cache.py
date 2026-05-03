"""Cache helpers for the Forecast users list."""

from typing import Any

from core.cache.cache_manager import (
    DEFAULT_TTL,
    clear_cache,
    get_cache,
    is_cached,
    set_cache_with_ttl,
)
from forecast.cache.provider import PROVIDER_ID

# In-process cache entry for the full Forecast people list.
_CACHE_KEY = "users:list"


def _is_active(user: dict[str, Any]) -> bool:
    """Return whether a cached user row counts as active.

    Supports both legacy ``is_active`` flags and Forecast's ``archived`` field.
    """
    if "is_active" in user:
        return bool(user.get("is_active"))
    if "archived" in user:
        return not bool(user.get("archived"))
    return True


async def get_cached_users(
    is_active: bool | None = None,
) -> list[dict[str, Any]] | None:
    """Return users from cache with optional filtering.

    Returns:
        Filtered list of users, or ``None`` if not cached.
    """
    if not await is_cached(PROVIDER_ID, _CACHE_KEY):
        return None

    users = await get_cache(PROVIDER_ID, _CACHE_KEY) or []
    if is_active is None:
        return users

    return [user for user in users if _is_active(user) is is_active]


async def set_cached_users(data: list[dict[str, Any]]) -> None:
    """Store the full users list in cache."""
    await set_cache_with_ttl(PROVIDER_ID, _CACHE_KEY, data, DEFAULT_TTL)


async def clear_users_cache() -> None:
    """Clear the cached users list."""
    await clear_cache(PROVIDER_ID, _CACHE_KEY)
