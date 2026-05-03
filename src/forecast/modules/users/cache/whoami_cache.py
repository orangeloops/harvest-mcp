"""Cache helpers for the Forecast whoami (current user) response."""

from typing import Any, cast

from core.cache.cache_manager import (
    DEFAULT_TTL,
    clear_cache,
    get_cache,
    set_cache_with_ttl,
)
from forecast.cache.provider import PROVIDER_ID

# In-process cache entry for the Forecast ``whoami`` JSON payload.
_CACHE_KEY = "users:me"


async def get_cached_whoami() -> dict[str, Any] | None:
    """Return cached whoami response, or ``None`` if not cached."""
    return cast("dict[str, Any] | None", await get_cache(PROVIDER_ID, _CACHE_KEY))


async def set_cached_whoami(data: dict[str, Any]) -> None:
    """Store the whoami response in cache."""
    await set_cache_with_ttl(PROVIDER_ID, _CACHE_KEY, data, DEFAULT_TTL)


async def clear_whoami_cache() -> None:
    """Clear the cached whoami response."""
    await clear_cache(PROVIDER_ID, _CACHE_KEY)
