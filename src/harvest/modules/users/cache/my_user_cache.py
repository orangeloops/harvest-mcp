"""Cache helpers for the authenticated Harvest user (users/me)."""

from typing import Any, cast

from core.cache.cache_manager import (
    DEFAULT_TTL,
    clear_cache,
    get_cache,
    set_cache_with_ttl,
)
from harvest.cache.provider import PROVIDER_ID

_CACHE_KEY = "users:me"


async def get_cached_my_user() -> dict[str, Any] | None:
    """Return cached ``/users/me`` response, or ``None``."""
    return cast("dict[str, Any] | None", await get_cache(PROVIDER_ID, _CACHE_KEY))


async def set_cached_my_user(data: dict[str, Any]) -> None:
    """Store the ``/users/me`` response in cache."""
    await set_cache_with_ttl(PROVIDER_ID, _CACHE_KEY, data, DEFAULT_TTL)


async def clear_my_user_cache() -> None:
    """Clear the cached ``/users/me`` response."""
    await clear_cache(PROVIDER_ID, _CACHE_KEY)
