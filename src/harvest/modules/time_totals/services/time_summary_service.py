"""Basic planned-vs-tracked comparison service."""

from __future__ import annotations

from typing import Any

from core.helpers.date import parse_iso_date
from forecast.modules.assignments.services.assignments_service import (
    fetch_assignments,
    sum_assignment_hours,
)
from forecast.modules.users.services.users_service import (
    fetch_users as forecast_fetch_users,
)
from harvest.modules.time_entries.services.time_entries_service import (
    fetch_time_entries_response,
)
from harvest.modules.users.services.users_service import (
    fetch_my_user,
    find_user_by_id,
    find_user_by_name,
)


async def _resolve_harvest_user(
    user_id: int | None,
    user_name: str | None,
) -> tuple[int, str]:
    """Resolve exactly one Harvest user and return ``(id, display_name)``."""
    if user_id is not None and user_name is not None:
        raise ValueError("Provide either user_id or user_name, not both.")

    if user_name is not None:
        user = await find_user_by_name(user_name)
    elif user_id is not None:
        user = await find_user_by_id(user_id)
    else:
        user = await fetch_my_user()

    display_name = f"{user.first_name or ''} {user.last_name or ''}".strip()
    return user.id, display_name or user.email or f"User {user.id}"


async def _resolve_forecast_user_id(harvest_user_id: int) -> int:
    """Map a Harvest user id to the linked Forecast person id."""
    forecast_users = await forecast_fetch_users(is_active=True)
    for user in forecast_users:
        if user.harvest_user_id == harvest_user_id:
            return user.id
    raise ValueError(
        f"Harvest user_id={harvest_user_id} has no linked Forecast profile."
    )


async def _tracked_hours(
    start_date: str,
    end_date: str,
    harvest_user_id: int,
) -> float:
    """Sum ``hours`` across all Harvest time entries for the user and range."""
    response = await fetch_time_entries_response(
        {
            "from": start_date,
            "to": end_date,
            "user_id": str(harvest_user_id),
        },
        fetch_all=True,
    )
    entries = response.get("time_entries", [])
    return round(sum(float(entry.get("hours") or 0) for entry in entries), 2)


async def build_time_summary(
    start_date: str,
    end_date: str,
    user_id: int | None = None,
    user_name: str | None = None,
) -> dict[str, Any]:
    """Build a basic planned-vs-tracked comparison for one user."""
    start = parse_iso_date(start_date)
    end = parse_iso_date(end_date)
    if start > end:
        raise ValueError(
            f"start_date ({start_date}) must be before end_date ({end_date})"
        )

    harvest_user_id, display_name = await _resolve_harvest_user(user_id, user_name)
    forecast_user_id = await _resolve_forecast_user_id(harvest_user_id)

    assignments = await fetch_assignments(
        source="user",
        source_id=forecast_user_id,
        start_date=start_date,
        end_date=end_date,
    )
    planned_hours, _projects = sum_assignment_hours(
        assignments,
        start,
        end,
        working_days=None,
    )
    tracked_hours = await _tracked_hours(start_date, end_date, harvest_user_id)

    return {
        "start_date": start_date,
        "end_date": end_date,
        "harvest_user_id": harvest_user_id,
        "forecast_user_id": forecast_user_id,
        "user_name": display_name,
        "planned_hours": planned_hours,
        "tracked_hours": tracked_hours,
        "delta_hours": round(tracked_hours - planned_hours, 2),
        "assignment_count": len(assignments),
    }
