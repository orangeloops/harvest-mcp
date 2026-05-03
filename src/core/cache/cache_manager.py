"""Minimal in-memory cache for the open source server."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

# Default cache entry lifetime (five minutes).
DEFAULT_TTL = 5 * 60


@dataclass
class _CacheEntry:
    """Single in-memory cache row with optional wall-clock expiry."""

    data: Any
    expires_at: float | None


_STORE: dict[tuple[str, str], _CacheEntry] = {}
# Global map keyed by ``(provider_id, cache_key)``.


def _key(provider_id: str, cache_key: str) -> tuple[str, str]:
    """Build the composite store key for ``provider_id`` and ``cache_key``."""
    return provider_id, cache_key


def _is_expired(entry: _CacheEntry) -> bool:
    """Return True when ``entry`` has an expiry time in the past."""
    return entry.expires_at is not None and time.time() > entry.expires_at


async def clear_cache(provider_id: str, cache_key: str) -> None:
    """Clear one cache entry for ``provider_id``."""
    _STORE.pop(_key(provider_id, cache_key), None)


async def clear_cache_by_prefix(provider_id: str, prefix: str) -> None:
    """Clear provider entries whose cache key starts with ``prefix``."""
    for store_key in list(_STORE):
        if store_key[0] == provider_id and store_key[1].startswith(prefix):
            _STORE.pop(store_key, None)


async def get_cache(provider_id: str, cache_key: str) -> Any | None:
    """Return cached data when present and not expired."""
    store_key = _key(provider_id, cache_key)
    entry = _STORE.get(store_key)
    if entry is None:
        return None
    if _is_expired(entry):
        _STORE.pop(store_key, None)
        return None
    return entry.data


async def set_cache_with_ttl(
    provider_id: str,
    cache_key: str,
    data: Any,
    ttl_seconds: int = DEFAULT_TTL,
) -> None:
    """Store cached data for ``ttl_seconds`` seconds."""
    if data is None or ttl_seconds <= 0:
        _STORE.pop(_key(provider_id, cache_key), None)
        return

    # Enterprise: replace with multi-tier cache providers here.
    _STORE[_key(provider_id, cache_key)] = _CacheEntry(
        data=data,
        expires_at=time.time() + ttl_seconds,
    )


async def is_cached(provider_id: str, cache_key: str) -> bool:
    """Return True when an entry is present and valid."""
    return await get_cache(provider_id, cache_key) is not None


async def get_remaining_ttl(provider_id: str, cache_key: str) -> float:
    """Return remaining TTL in seconds, or 0 when missing/expired."""
    entry = _STORE.get(_key(provider_id, cache_key))
    if entry is None or _is_expired(entry) or entry.expires_at is None:
        return 0
    return max(0, entry.expires_at - time.time())
