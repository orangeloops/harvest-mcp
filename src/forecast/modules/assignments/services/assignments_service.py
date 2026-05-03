"""Assignment data access for Forecast."""

from datetime import date, datetime
from typing import Any, Literal

from core.api.pagination import fetch_all_pages
from core.helpers.date import parse_iso_date
from core.helpers.time import SECONDS_PER_HOUR
from forecast.api import forecast_request
from forecast.modules.assignments.services.capacity_service import (
    count_working_days,
)
from forecast.modules.users.services.models import ForecastWorkingDays


def _format_date(value: str) -> str:
    """Parse a date string and return it in yyyy-MM-dd format."""
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d-%m-%Y", "%B %d, %Y", "%b %d, %Y"):
        try:
            return datetime.strptime(value, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError(f"Unable to parse date '{value}'. Please use YYYY-MM-DD format.")


def sum_assignment_hours(
    assignments: list[dict[str, Any]],
    period_start: date,
    period_end: date,
    working_days: ForecastWorkingDays | None,
) -> tuple[float, list[dict[str, Any]]]:
    """Sum planned assignment hours per project within a period.

    Overlaps each assignment with ``[period_start, period_end]``, counts
    working days in the overlap, and multiplies by per-day hours from
    ``allocation`` (seconds per day).

    Returns:
        Total hours across projects and a list of per-project
        ``{"project_id": ..., "hours": ...}`` dictionaries.
    """
    project_hours: dict[int, float] = {}

    for assignment in assignments:
        try:
            assignment_start = parse_iso_date(assignment["start_date"])
            assignment_end = parse_iso_date(assignment["end_date"])
        except (KeyError, ValueError):
            continue

        overlap_start = max(assignment_start, period_start)
        overlap_end = min(assignment_end, period_end)
        if overlap_start > overlap_end:
            continue

        allocation_seconds = assignment.get("allocation") or 0
        hours_per_day = allocation_seconds / SECONDS_PER_HOUR
        num_days = count_working_days(overlap_start, overlap_end, working_days)
        hours = round(num_days * hours_per_day, 2)

        project_id = assignment.get("project_id")
        if project_id is None:
            continue

        project_hours[project_id] = round(project_hours.get(project_id, 0) + hours, 2)

    total_hours = round(sum(project_hours.values()), 2)
    projects = [
        {"project_id": project_id, "hours": hours}
        for project_id, hours in project_hours.items()
    ]
    return total_hours, projects


async def fetch_assignments(
    start_date: str,
    end_date: str,
    source: Literal["project", "user"],
    source_id: int,
    state: str | None = None,
) -> list[dict[str, Any]]:
    """Fetch assignments filtered by source entity and date range.

    Args:
        start_date: Start date in YYYY-MM-DD format.
        end_date: End date in YYYY-MM-DD format.
        source: The type of entity to filter by: "project" or "user".
        source_id: The ID of the source entity.
        state: Optional assignment state filter (e.g. "active").
            If omitted, returns assignments in any state.

    Returns:
        List of assignment payloads.
    """
    param_key = "person_id" if source == "user" else "project_id"

    params = {
        "start_date": _format_date(start_date),
        "end_date": _format_date(end_date),
        param_key: str(source_id),
    }

    if state is not None:
        params["state"] = state

    response = await fetch_all_pages(
        forecast_request, "assignments", "assignments", params=params
    )
    return response.get("assignments", [])
