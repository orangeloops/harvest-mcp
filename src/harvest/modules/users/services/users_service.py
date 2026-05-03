"""User data access with cache support."""

from __future__ import annotations

import asyncio
from typing import Any

from fastmcp.exceptions import ToolError

from core.api.pagination import fetch_all_pages
from core.helpers.models import parse_list, parse_one
from harvest.api import harvest_request
from harvest.modules.users.cache.my_user_cache import (
    get_cached_my_user,
    set_cached_my_user,
)
from harvest.modules.users.cache.user_projects_cache import (
    get_cached_user_projects,
    set_cached_user_projects,
)
from harvest.modules.users.cache.users_cache import (
    get_cached_users,
    set_cached_users,
)
from harvest.modules.users.services.models import HarvestUser


def _normalize_user_id(user_id: int | str) -> int | str:
    """Normalize numeric string IDs to integers."""
    if isinstance(user_id, str) and user_id.isdigit():
        return int(user_id)
    return user_id


async def fetch_users(
    is_active: bool | None = None, use_cache: bool = True
) -> list[HarvestUser]:
    """List users with optional filtering, using cache when available."""
    raw_users = await _fetch_raw_users(use_cache=use_cache)

    if is_active is not None:
        raw_users = [u for u in raw_users if u.get("is_active") is is_active]

    return parse_list(HarvestUser, raw_users)


async def _fetch_raw_users(use_cache: bool = True) -> list[dict[str, Any]]:
    """Load deduplicated raw user dicts from cache or the Harvest API."""
    if use_cache:
        cached = await get_cached_users(is_active=None)
        if cached is not None:
            return cached

    users: list[dict[str, Any]] = []
    for active_flag in ("true", "false"):
        response = await fetch_all_pages(
            harvest_request, "users", "users", {"is_active": active_flag}
        )
        users.extend(response.get("users", []))

    users_by_id: dict[int, dict[str, Any]] = {}
    for user in users:
        user_id = user.get("id")
        if user_id is not None:
            users_by_id[user_id] = user

    deduped = list(users_by_id.values())
    await set_cached_users(deduped)
    return deduped


async def find_user_by_id(user_id: int | str, use_cache: bool = True) -> HarvestUser:
    """Find a user by ID. Raises ``ToolError`` if not found."""
    raw_users = await _fetch_raw_users(use_cache=use_cache)
    user_id = _normalize_user_id(user_id)

    for user in raw_users:
        if user.get("id") == user_id:
            return parse_one(HarvestUser, user)

    raise ToolError(f"No user found with ID: {user_id}")


async def fetch_my_user(use_cache: bool = True) -> HarvestUser:
    """Fetch the authenticated user, using cache when available."""
    if use_cache:
        cached = await get_cached_my_user()
        if cached is not None:
            return parse_one(HarvestUser, cached)

    response = await harvest_request("users/me")
    await set_cached_my_user(response)
    return parse_one(HarvestUser, response)


async def find_user_by_name(name: str) -> HarvestUser:
    """Find a user by name. Raises ``ToolError`` if not found or ambiguous."""
    from core.helpers.name_resolver import resolve_by_name

    users = await fetch_users()
    return resolve_by_name(
        users,
        name,
        entity_type="user",
        match_fields=lambda u: [
            u.first_name or "",
            u.last_name or "",
            f"{u.first_name or ''} {u.last_name or ''}",
        ],
        format_item=lambda m: f"{m.first_name} {m.last_name} (ID: {m.id}, {m.email})",
    )


async def fetch_user_projects(
    user_id: int,
    is_active: bool | None = None,
    updated_since: str | None = None,
    use_cache: bool = True,
) -> list[dict[str, Any]]:
    """Fetch all project assignments for a user.

    Each entry contains the full project + assignment metadata. We keep
    this returning raw dicts because the project/assignment shape is a
    cross-domain blend that doesn't fit a single Pydantic model neatly;
    the tool projects via field sets.
    """
    from harvest.modules.projects.services.projects_service import (
        fetch_projects,
        find_project_by_id,
    )

    if use_cache:
        cached = await get_cached_user_projects(user_id, is_active, updated_since)
        if cached is not None:
            return cached

    params: dict[str, str] = {"user_id": str(user_id)}
    if is_active is not None:
        params["is_active"] = "true" if is_active else "false"
    if updated_since is not None:
        params["updated_since"] = updated_since

    response = await fetch_all_pages(
        harvest_request, "user_assignments", "user_assignments", params
    )

    assignments = response.get("user_assignments", [])

    await fetch_projects(use_cache=True)

    async def _build_entry(assignment: dict[str, Any]) -> dict[str, Any]:
        """Pair each assignment with its full project payload for tool projection."""
        project_id = (assignment.get("project") or {}).get("id")
        if project_id is None:
            return {
                "project": assignment.get("project") or {},
                "assignment": assignment,
            }
        project = await find_project_by_id(project_id)
        return {
            "project": project.model_dump(mode="json"),
            "assignment": assignment,
        }

    results = list(await asyncio.gather(*[_build_entry(a) for a in assignments]))

    if use_cache:
        await set_cached_user_projects(user_id, is_active, updated_since, results)

    return results
