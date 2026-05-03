"""Get time totals grouped by project."""

from datetime import date
from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from harvest.modules.clients.handlers.resolve_client import resolve_client
from harvest.modules.projects.handlers.resolve_project import resolve_project
from harvest.modules.time_totals.helpers.time_totals_helper import (
    fetch_time_totals,
)
from harvest.modules.time_totals.services.models import HarvestTimeTotalsOut


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_get_time_total_by_project",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"harvest", "time_totals"},
        timeout=30.0,
    )
    async def get_time_total_by_project(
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
        client_id: Annotated[
            int | None,
            Field(
                description="Scoping filter — only include projects for this client ID.",
                ge=1,
            ),
        ] = None,
        client_name: Annotated[
            str | None,
            Field(
                description="Scoping filter — only include projects for this client (partial match)."
            ),
        ] = None,
        project_id: Annotated[
            int | None,
            Field(description="Filter results to a specific project ID.", ge=1),
        ] = None,
        project_name: Annotated[
            str | None,
            Field(
                description="Filter by project name (partial match, case-insensitive)."
            ),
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
        """Get time totals grouped by project — returns a list of projects with their hours.

        Returns a breakdown list where each row is a project with total, billable, and
        non-billable hours. Uses the official Harvest Time Reports API.
        Supports optional client scoping filter (Harvest API-native capability).

        Routing: Use when the query asks for hours "by project", "per project", or a
        project-level breakdown/summary over a date range. Also use when scoping
        project results to a specific client.
        Do NOT use when the query also filters by user simultaneously —
        use harvest_get_time_total_multi_filter for cross-dimensional queries.

        Do NOT use when:
        - The query involves filtering by user AND project simultaneously
          (use harvest_get_time_total_multi_filter)
        - The query asks for planned vs tracked comparison
          (use harvest_get_planned_vs_tracked)
        - The query asks for individual time entry records
          (use harvest_get_time_entries)

        Supported dimensions: project (grouping), client (scoping filter — narrows results
        to projects under a specific client, but does not add a client grouping dimension).
        Does NOT support user filtering.

        Keywords: hours by project, project breakdown, project totals,
        project summary.

        Ranges longer than 365 days are automatically split into chunks.
        """
        today = date.today().isoformat()
        if start_date is None:
            start_date = today
        if end_date is None:
            end_date = today

        if client_id is not None or client_name is not None:
            client = await resolve_client(client_id, client_name)
            client_id = client.id

        if project_id is not None or project_name is not None:
            project = await resolve_project(project_id, project_name)
            project_id = project.id

        extra_params = {}
        if client_id is not None:
            extra_params["client_id"] = str(client_id)

        response = await fetch_time_totals(
            report_type="projects",
            start_date=start_date,
            end_date=end_date,
            include_fixed_fee=include_fixed_fee,
            fetch_all=fetch_all,
            extra_params=extra_params,
        )

        results = response.get("results", [])
        if project_id is not None:
            results = [item for item in results if item.get("project_id") == project_id]
        if client_id is not None:
            results = [item for item in results if item.get("client_id") == client_id]

        filtered_response = dict(response)
        filtered_response["results"] = results
        filtered_response["total_entries"] = len(results)
        filtered_response["fetched_all_pages"] = bool(fetch_all)

        return HarvestTimeTotalsOut.model_validate(filtered_response)
