"""Get time totals grouped by task within a project."""

from datetime import date
from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from harvest.modules.projects.handlers.resolve_project import resolve_project
from harvest.modules.time_totals.services.models import HarvestTimeTotalsOut
from harvest.modules.time_totals.services.task_totals_service import (
    build_project_task_totals,
)


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_get_time_total_by_tasks",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"harvest", "time_totals"},
        timeout=30.0,
    )
    async def get_time_total_by_tasks(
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
        project_id: Annotated[
            int | None,
            Field(
                description="The project ID (required — provide this or project_name).",
                ge=1,
            ),
        ] = None,
        project_name: Annotated[
            str | None,
            Field(description="The project name (partial match, case-insensitive)."),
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
        """Get time totals grouped by task within a specific project.

        Returns a breakdown list where each row is a task with total, billable, and
        non-billable hours scoped to one project. Requires a project to be specified.
        Uses the official Harvest Time Reports API with supplemental time entry
        calculations for shared/default tasks.

        Routing: Use when the query asks for hours "by task" for a specific project,
        or a task-level breakdown within a project.
        Do NOT use without specifying a project — this tool requires project context.

        Do NOT use when:
        - The query asks for hours by client, project, or user
          (use the appropriate harvest_get_time_total_by_* tool)
        - The query involves cross-dimensional filtering
          (use harvest_get_time_total_multi_filter)
        - The query asks for planned vs tracked comparison
          (use harvest_get_planned_vs_tracked)
        - The query asks for individual time entry records
          (use harvest_get_time_entries)

        Supported dimensions: task (grouping), project (required scoping).
        Does NOT support client or user filtering.

        Keywords: hours by task, task breakdown, task totals, project tasks.
        """
        today = date.today().isoformat()
        if start_date is None:
            start_date = today
        if end_date is None:
            end_date = today

        project = await resolve_project(project_id, project_name)

        return await build_project_task_totals(
            project_id=project.id,
            start_date=start_date,
            end_date=end_date,
            include_fixed_fee=include_fixed_fee,
            fetch_all=fetch_all,
        )
