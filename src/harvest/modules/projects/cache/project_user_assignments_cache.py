"""Cache helpers for Harvest project user assignments."""

from typing import Any, cast

from core.cache.cache_manager import (
    DEFAULT_TTL,
    clear_cache_by_prefix,
    get_cache,
    set_cache_with_ttl,
)
from harvest.cache.provider import PROVIDER_ID

_PREFIX = "projects:assignments:"


def _make_key(project_id: int, is_active: bool | None) -> str:
    """Build a deterministic cache key for project user-assignment fetches."""
    active_flag = "all"
    if is_active is True:
        active_flag = "true"
    elif is_active is False:
        active_flag = "false"
    return f"{_PREFIX}{project_id}:{active_flag}"


async def get_cached_project_user_assignments(
    project_id: int,
    is_active: bool | None = None,
) -> list[dict[str, Any]] | None:
    """Return cached project user assignments, or ``None``."""
    return cast(
        "list[dict[str, Any]] | None",
        await get_cache(PROVIDER_ID, _make_key(project_id, is_active)),
    )


async def set_cached_project_user_assignments(
    project_id: int,
    is_active: bool | None,
    data: list[dict[str, Any]],
) -> None:
    """Store project user assignments in cache."""
    await set_cache_with_ttl(
        PROVIDER_ID, _make_key(project_id, is_active), data, DEFAULT_TTL
    )


async def clear_project_user_assignments_cache() -> None:
    """Clear all cached project user assignment responses."""
    await clear_cache_by_prefix(PROVIDER_ID, _PREFIX)
