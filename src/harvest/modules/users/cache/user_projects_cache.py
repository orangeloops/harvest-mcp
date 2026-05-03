"""Cache helpers for Harvest user project assignments."""

from typing import Any, cast

from core.cache.cache_manager import (
    DEFAULT_TTL,
    clear_cache_by_prefix,
    get_cache,
    set_cache_with_ttl,
)
from harvest.cache.provider import PROVIDER_ID

_PREFIX = "users:projects:"


def _make_key(
    user_id: int | None,
    is_active: bool | None,
    updated_since: str | None,
) -> str:
    """Build a deterministic cache key for user project-assignment fetches."""
    active_flag = "all"
    if is_active is True:
        active_flag = "true"
    elif is_active is False:
        active_flag = "false"
    return f"{_PREFIX}{user_id}:{active_flag}:{updated_since or 'none'}"


async def get_cached_user_projects(
    user_id: int | None,
    is_active: bool | None = None,
    updated_since: str | None = None,
) -> list[dict[str, Any]] | None:
    """Return cached user project assignments, or ``None``."""
    return cast(
        "list[dict[str, Any]] | None",
        await get_cache(PROVIDER_ID, _make_key(user_id, is_active, updated_since)),
    )


async def set_cached_user_projects(
    user_id: int | None,
    is_active: bool | None,
    updated_since: str | None,
    data: list[dict[str, Any]],
) -> None:
    """Store user project assignments in cache."""
    key = _make_key(user_id, is_active, updated_since)
    await set_cache_with_ttl(PROVIDER_ID, key, data, DEFAULT_TTL)


async def clear_user_projects_cache() -> None:
    """Clear all cached user project assignment responses."""
    await clear_cache_by_prefix(PROVIDER_ID, _PREFIX)
