"""Cache helpers for the Forecast clients list."""

from typing import Any

from core.cache.cache_manager import (
    DEFAULT_TTL,
    clear_cache,
    get_cache,
    is_cached,
    set_cache_with_ttl,
)
from forecast.cache.provider import PROVIDER_ID

# In-process cache entry for the full Forecast clients list.
_CACHE_KEY = "clients:list"


def _is_active(client: dict[str, Any]) -> bool:
    """Return whether a cached client row counts as active.

    Supports both legacy ``is_active`` flags and Forecast's ``archived`` field.
    """
    if "is_active" in client:
        return bool(client.get("is_active"))
    if "archived" in client:
        return not bool(client.get("archived"))
    return True


async def get_cached_clients(
    is_active: bool | None = None,
) -> list[dict[str, Any]] | None:
    """Return clients from cache with optional filtering.

    Returns:
        Filtered list of clients, or ``None`` if not cached.
    """
    if not await is_cached(PROVIDER_ID, _CACHE_KEY):
        return None

    clients = await get_cache(PROVIDER_ID, _CACHE_KEY) or []
    if is_active is None:
        return clients

    return [client for client in clients if _is_active(client) is is_active]


async def set_cached_clients(data: list[dict[str, Any]]) -> None:
    """Store the full clients list in cache."""
    await set_cache_with_ttl(PROVIDER_ID, _CACHE_KEY, data, DEFAULT_TTL)


async def clear_clients_cache() -> None:
    """Clear the cached clients list."""
    await clear_cache(PROVIDER_ID, _CACHE_KEY)
