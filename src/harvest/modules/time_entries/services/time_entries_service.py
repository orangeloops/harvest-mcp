"""Service layer for Harvest time-entry operations."""

from __future__ import annotations

from typing import Any

from core.api.pagination import fetch_all_pages
from core.helpers.models import parse_one
from harvest.api import harvest_request
from harvest.modules.time_entries.services.models import HarvestTimeEntry
from harvest.modules.time_totals.cache.time_entries_cache import (
    get_cached_time_entries,
    set_cached_time_entries,
)


async def fetch_time_entries_response(
    params: dict[str, str],
    *,
    fetch_all: bool,
    use_cache: bool = True,
) -> dict[str, Any]:
    """Fetch a raw Harvest time-entries response with optional pagination/cache."""
    if fetch_all:
        if use_cache:
            cached = await get_cached_time_entries(params)
            if cached is not None:
                return cached

        response = await fetch_all_pages(
            harvest_request,
            "time_entries",
            "time_entries",
            params,
        )
        if use_cache:
            await set_cached_time_entries(params, response)
        return response

    return await harvest_request("time_entries", params)


async def create_time_entry(
    *,
    project_id: int,
    task_id: int,
    spent_date: str,
    hours: float,
    notes: str | None = None,
) -> HarvestTimeEntry:
    """Create a Harvest time entry and return the parsed rich model."""
    params: dict[str, int | float | str] = {
        "project_id": project_id,
        "task_id": task_id,
        "spent_date": spent_date,
        "hours": hours,
    }

    if notes:
        params["notes"] = notes

    response = await harvest_request("time_entries", params, method="POST")
    return parse_one(HarvestTimeEntry, response)


async def start_timer(
    *,
    project_id: int,
    task_id: int,
    notes: str | None = None,
) -> HarvestTimeEntry:
    """Start a Harvest timer and return the parsed rich time entry."""
    params: dict[str, int | str] = {
        "project_id": project_id,
        "task_id": task_id,
    }

    if notes:
        params["notes"] = notes

    response = await harvest_request("time_entries", params, method="POST")
    return parse_one(HarvestTimeEntry, response)


async def stop_timer(time_entry_id: int) -> HarvestTimeEntry:
    """Stop a Harvest timer and return the parsed rich time entry."""
    response = await harvest_request(
        f"time_entries/{time_entry_id}/stop",
        method="PATCH",
    )
    return parse_one(HarvestTimeEntry, response)
