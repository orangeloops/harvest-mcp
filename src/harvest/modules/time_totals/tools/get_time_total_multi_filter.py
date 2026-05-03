"""Get total hours filtered across multiple dimensions."""

from datetime import date
from typing import Annotated

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from harvest.modules.clients.handlers.resolve_client import resolve_client
from harvest.modules.projects.handlers.resolve_project import resolve_project
from harvest.modules.time_entries.services.time_entries_service import (
    fetch_time_entries_response,
)
from harvest.modules.time_totals.services.models import (
    HarvestMultiFilterFilters,
    HarvestMultiFilterTotalsOut,
)
from harvest.modules.users.handlers.resolve_user import resolve_user


def _entry_hours(entry: dict[str, object]) -> float:
    """Return logged hours from a raw time-entry dict, or ``0.0`` if missing."""
    value = entry.get("hours")
    if isinstance(value, int | float | str):
        return float(value)
    return 0.0


def _sum_entries(entries: list[dict[str, object]]) -> tuple[float, float, float]:
    """Aggregate billable, non-billable, and total hours from raw entries."""
    billable_hours = 0.0
    non_billable_hours = 0.0

    for entry in entries:
        hours = _entry_hours(entry)
        if entry.get("billable"):
            billable_hours += hours
        else:
            non_billable_hours += hours

    total_hours = billable_hours + non_billable_hours
    return (
        round(billable_hours, 2),
        round(non_billable_hours, 2),
        round(total_hours, 2),
    )


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_get_time_total_multi_filter",
        annotations=ToolAnnotations(
            readOnlyHint=True,
            idempotentHint=True,
            openWorldHint=True,
        ),
        tags={"harvest", "time_totals"},
        timeout=30.0,
    )
    async def get_time_total_multi_filter(
        start_date: Annotated[
            str | None,
            Field(
                description="Start date (YYYY-MM-DD). Defaults to today.",
                pattern=r"^\d{4}-\d{2}-\d{2}$",
            ),
        ] = None,
        end_date: Annotated[
            str | None,
            Field(
                description="End date (YYYY-MM-DD). Defaults to today.",
                pattern=r"^\d{4}-\d{2}-\d{2}$",
            ),
        ] = None,
        user_id: Annotated[
            int | None,
            Field(description="Filter by user ID (or use user_name).", ge=1),
        ] = None,
        user_name: Annotated[
            str | None,
            Field(description="Filter by user name (partial match, case-insensitive)."),
        ] = None,
        client_id: Annotated[
            int | None,
            Field(description="Filter by client ID (or use client_name).", ge=1),
        ] = None,
        client_name: Annotated[
            str | None,
            Field(
                description="Filter by client name (partial match, case-insensitive)."
            ),
        ] = None,
        project_id: Annotated[
            int | None,
            Field(description="Filter by project ID (or use project_name).", ge=1),
        ] = None,
        project_name: Annotated[
            str | None,
            Field(
                description="Filter by project name (partial match, case-insensitive)."
            ),
        ] = None,
    ) -> HarvestMultiFilterTotalsOut:
        """Return one tracked-hours total across optional filters.

        Uses the official Harvest time entries API, fetches all matching
        entries, and aggregates billable, non-billable, and total hours.
        """
        today = date.today().isoformat()
        start_date = start_date or today
        end_date = end_date or today

        has_client = client_id is not None or client_name is not None
        has_project = project_id is not None or project_name is not None
        has_user = user_id is not None or user_name is not None

        if not (has_client or has_project or has_user):
            raise ToolError(
                "At least one client, project, or user filter must be provided."
            )

        try:
            if has_client:
                client = await resolve_client(client_id, client_name)
                client_id = client.id
            if has_project:
                project = await resolve_project(project_id, project_name)
                project_id = project.id
            if has_user:
                user = await resolve_user(user_id, user_name)
                user_id = user.id
        except ValueError as exc:
            raise ToolError(str(exc)) from exc

        params = {"from": start_date, "to": end_date}
        if client_id is not None:
            params["client_id"] = str(client_id)
        if project_id is not None:
            params["project_id"] = str(project_id)
        if user_id is not None:
            params["user_id"] = str(user_id)

        response = await fetch_time_entries_response(params, fetch_all=True)
        entries = response.get("time_entries", [])
        billable_hours, non_billable_hours, total_hours = _sum_entries(entries)

        return HarvestMultiFilterTotalsOut(
            billable_hours=billable_hours,
            non_billable_hours=non_billable_hours,
            total_hours=total_hours,
            filters=HarvestMultiFilterFilters(
                start_date=start_date,
                end_date=end_date,
                user_id=user_id,
                client_id=client_id,
                project_id=project_id,
            ),
        )
