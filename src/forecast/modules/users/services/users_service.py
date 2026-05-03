"""User data access with cache support.

Returns Pydantic models — see ``services/models.py``. The cache layer
keeps storing raw API dicts.
"""

from __future__ import annotations

from typing import Any

from fastmcp.exceptions import ToolError

from core.api.pagination import fetch_all_pages
from core.helpers.models import parse_list, parse_one
from forecast.api import forecast_request
from forecast.modules.users.cache.users_cache import (
    get_cached_users,
    set_cached_users,
)
from forecast.modules.users.cache.whoami_cache import (
    get_cached_whoami,
    set_cached_whoami,
)
from forecast.modules.users.services.models import ForecastUser


def _is_user_active(user: dict[str, Any]) -> bool:
    """A user is active if they have not been archived (per Forecast API)."""
    return not bool(user.get("archived"))


async def fetch_users(
    is_active: bool | None = None, use_cache: bool = True
) -> list[ForecastUser]:
    """List users with optional filtering, using cache when available."""
    raw_users = await _fetch_raw_users(use_cache=use_cache)

    if is_active is not None:
        raw_users = [u for u in raw_users if _is_user_active(u) is is_active]

    return parse_list(ForecastUser, raw_users)


async def _fetch_raw_users(use_cache: bool = True) -> list[dict[str, Any]]:
    """Load raw people dicts from cache or the Forecast API, deduplicated by id."""
    if use_cache:
        cached = await get_cached_users(is_active=None)
        if cached is not None:
            return cached

    response = await fetch_all_pages(forecast_request, "people", "people")
    users = response.get("people", [])

    users_by_id: dict[int, dict[str, Any]] = {}
    for user in users:
        user_id = user.get("id")
        if user_id is not None:
            users_by_id[user_id] = user

    deduped = list(users_by_id.values())
    await set_cached_users(deduped)
    return deduped


async def find_user_by_name(name: str) -> ForecastUser:
    """Find a user by name. Raises ``ToolError`` if not found or ambiguous."""
    from core.helpers.name_resolver import resolve_by_name

    def _user_display(m: ForecastUser) -> str:
        """Format a user for disambiguation lines in name-resolution errors."""
        display = f"{m.first_name or ''} {m.last_name or ''}".strip() or "Unknown"
        return (
            f"{display} (ID: {m.id}, {m.email})"
            if m.email
            else f"{display} (ID: {m.id})"
        )

    users = await fetch_users()
    return resolve_by_name(
        users,
        name,
        entity_type="user",
        match_fields=lambda u: [
            u.first_name or "",
            u.last_name or "",
            f"{u.first_name or ''} {u.last_name or ''}".strip(),
        ],
        format_item=_user_display,
    )


async def find_user_by_id(user_id: int | str, use_cache: bool = True) -> ForecastUser:
    """Find a user by ID. Raises ``ToolError`` if not found."""
    raw_users = await _fetch_raw_users(use_cache=use_cache)
    if isinstance(user_id, str) and user_id.isdigit():
        user_id = int(user_id)

    for user in raw_users:
        if user.get("id") == user_id:
            return parse_one(ForecastUser, user)

    raise ToolError(f"No user found with ID: {user_id}")


async def fetch_my_user(use_cache: bool = True) -> ForecastUser:
    """Fetch the authenticated user, using cache when available."""
    if use_cache:
        cached = await get_cached_whoami()
        if cached is not None:
            response = cached
        else:
            response = await forecast_request("whoami")
            await set_cached_whoami(response)
    else:
        response = await forecast_request("whoami")
        await set_cached_whoami(response)

    user_payload = response.get("current_user")
    user_id = user_payload.get("id") if isinstance(user_payload, dict) else None

    if user_id is None:
        raise ToolError("Unable to determine user ID from whoami response.")

    return await find_user_by_id(user_id, use_cache=use_cache)
