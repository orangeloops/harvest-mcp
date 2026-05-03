"""Get time totals grouped by user."""

from datetime import date
from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from harvest.modules.time_totals.helpers.time_totals_helper import (
    fetch_time_totals,
)
from harvest.modules.time_totals.services.models import HarvestTimeTotalsOut
from harvest.modules.users.handlers.resolve_user import resolve_user


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_get_time_total_by_user",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"harvest", "time_totals"},
        timeout=30.0,
    )
    async def get_time_total_by_user(
        start_date: Annotated[
            str | None,
            Field(
                description="Start date filter (YYYY-MM-DD). Defaults to today.",
                pattern=r"^\d{4}-\d{2}-\d{2}$",
            ),
        ] = None,
        end_date: Annotated[
            str | None,
            Field(
                description="End date filter (YYYY-MM-DD). Defaults to today.",
                pattern=r"^\d{4}-\d{2}-\d{2}$",
            ),
        ] = None,
        user_id: Annotated[
            int | None,
            Field(description="Filter results to a specific user ID.", ge=1),
        ] = None,
        user_name: Annotated[
            str | None,
            Field(description="Filter by user name (partial match, case-insensitive)."),
        ] = None,
        include_fixed_fee: Annotated[
            bool,
            Field(description="Include fixed-fee projects (default: True)."),
        ] = True,
        fetch_all: Annotated[
            bool,
            Field(description="Auto-fetch all pages (default: True)."),
        ] = True,
    ) -> HarvestTimeTotalsOut:
        """Get time totals grouped by user — returns a list of users with their hours.

        Returns a breakdown list where each row is a user/team member with total,
        billable, and non-billable hours. Uses the official Harvest Time Reports API.

        Routing: Use when the query asks for hours "by user", "per person", "per team
        member", or a user-level breakdown/summary over a date range.
        Do NOT use when the query also filters by project or client simultaneously —
        use harvest_get_time_total_multi_filter for cross-dimensional queries.

        Do NOT use when:
        - The query involves filtering by client AND/OR project AND user simultaneously
          (use harvest_get_time_total_multi_filter)
        - The query asks for planned vs tracked comparison
          (use harvest_get_planned_vs_tracked)
        - The query asks for individual time entry records
          (use harvest_get_time_entries)

        Supported dimensions: user (grouping). Does NOT support client or project filtering.

        Keywords: hours by user, user breakdown, team hours, per
        person, user totals.

        Ranges longer than 365 days are automatically split into chunks.
        """
        today = date.today().isoformat()
        if start_date is None:
            start_date = today
        if end_date is None:
            end_date = today

        if user_id is not None or user_name is not None:
            user = await resolve_user(user_id, user_name)
            user_id = user.id

        response = await fetch_time_totals(
            report_type="team",
            start_date=start_date,
            end_date=end_date,
            include_fixed_fee=include_fixed_fee,
            fetch_all=fetch_all,
        )

        results = response.get("results", [])
        if user_id is not None:
            results = [item for item in results if item.get("user_id") == user_id]

        filtered_response = dict(response)
        filtered_response["results"] = results
        filtered_response["total_entries"] = len(results)
        filtered_response["fetched_all_pages"] = bool(fetch_all)

        return HarvestTimeTotalsOut.model_validate(filtered_response)
