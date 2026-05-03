"""Cache helpers for time entries queries."""

from typing import Any, cast

from core.cache.cache_manager import (
    DEFAULT_TTL,
    clear_cache_by_prefix,
    get_cache,
    set_cache_with_ttl,
)
from harvest.cache.provider import PROVIDER_ID

_PREFIX = "time_entries:"


def _make_key(params: dict[str, Any]) -> str:
    """Build a deterministic cache key from sorted time-entry query params."""
    items = sorted(params.items())
    params_key = "|".join(f"{key}={value}" for key, value in items)
    return f"{_PREFIX}{params_key}"


async def get_cached_time_entries(
    params: dict[str, Any],
) -> dict[str, Any] | None:
    """Return cached time entries when present."""
    return cast(
        "dict[str, Any] | None", await get_cache(PROVIDER_ID, _make_key(params))
    )


async def set_cached_time_entries(params: dict[str, Any], data: dict[str, Any]) -> None:
    """Store a time entries response."""
    await set_cache_with_ttl(PROVIDER_ID, _make_key(params), data, DEFAULT_TTL)


async def clear_time_entries_cache() -> None:
    """Clear all cached time entries responses."""
    await clear_cache_by_prefix(PROVIDER_ID, _PREFIX)
