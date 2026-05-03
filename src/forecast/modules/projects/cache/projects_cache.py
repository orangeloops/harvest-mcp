"""Cache helpers for the Forecast projects list."""

from typing import Any

from core.cache.cache_manager import (
    DEFAULT_TTL,
    clear_cache,
    get_cache,
    is_cached,
    set_cache_with_ttl,
)
from forecast.cache.provider import PROVIDER_ID

# In-process cache entry for the full Forecast projects list.
_CACHE_KEY = "projects:list"


def _is_active(project: dict[str, Any]) -> bool:
    """Return whether a cached project row counts as active.

    Supports both legacy ``is_active`` flags and Forecast's ``archived`` field.
    """
    if "is_active" in project:
        return bool(project.get("is_active"))
    if "archived" in project:
        return not bool(project.get("archived"))
    return True


async def get_cached_projects(
    client_id: int | None = None,
    is_active: bool | None = None,
) -> list[dict[str, Any]] | None:
    """Return projects from cache with optional filtering.

    Returns:
        Filtered list of projects, or ``None`` if not cached.
    """
    if not await is_cached(PROVIDER_ID, _CACHE_KEY):
        return None

    projects = await get_cache(PROVIDER_ID, _CACHE_KEY) or []
    if client_id is not None:
        projects = [
            project
            for project in projects
            if project.get("client_id") == client_id
            or project.get("client", {}).get("id") == client_id
        ]
    if is_active is not None:
        projects = [project for project in projects if _is_active(project) is is_active]

    return projects


async def set_cached_projects(data: list[dict[str, Any]]) -> None:
    """Store the full projects list in cache."""
    await set_cache_with_ttl(PROVIDER_ID, _CACHE_KEY, data, DEFAULT_TTL)


async def clear_projects_cache() -> None:
    """Clear the cached projects list."""
    await clear_cache(PROVIDER_ID, _CACHE_KEY)
