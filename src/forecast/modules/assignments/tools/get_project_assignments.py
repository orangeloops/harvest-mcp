"""List project assignments from Forecast."""

from typing import Annotated

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import parse_list, to_out, to_out_list
from forecast.modules.assignments.services.assignments_service import (
    fetch_assignments,
)
from forecast.modules.assignments.services.models import (
    ForecastAssignment,
    ForecastAssignmentOut,
    ForecastAssignmentsByProjectOut,
)
from forecast.modules.projects.handlers.resolve_project import resolve_project
from forecast.modules.projects.services.models import ForecastProjectOut


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="forecast_get_project_assignments",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"forecast", "assignments"},
        timeout=30.0,
    )
    async def get_project_assignments(
        start_date: Annotated[
            str | None,
            Field(
                description="Start date for the query range in YYYY-MM-DD format.",
                pattern=r"^\d{4}-\d{2}-\d{2}$",
            ),
        ] = None,
        end_date: Annotated[
            str | None,
            Field(
                description="End date for the query range in YYYY-MM-DD format.",
                pattern=r"^\d{4}-\d{2}-\d{2}$",
            ),
        ] = None,
        project_id: Annotated[
            int | None,
            Field(description="Forecast project ID.", ge=1),
        ] = None,
        project_name: Annotated[
            str | None,
            Field(description="Project name (partial match, case-insensitive)."),
        ] = None,
    ) -> ForecastAssignmentsByProjectOut:
        """List active assignments for a project within a date range.

        Use this tool for assignment/planning questions, for example:
        assignments, allocation, planned workload, or who is assigned
        between start_date and end_date.

        This tool is for date-based assignment data. If the user asks
        for project members/users (roster), prefer
        ``harvest_get_project_members``.
        """
        if not start_date or not end_date:
            raise ToolError("start_date and end_date are required")

        project_data = await resolve_project(project_id, project_name)

        raw = await fetch_assignments(
            source="project",
            source_id=project_data.id,
            start_date=start_date,
            end_date=end_date,
        )
        assignments = parse_list(ForecastAssignment, raw)

        return ForecastAssignmentsByProjectOut(
            assignments=to_out_list(ForecastAssignmentOut, assignments),
            total_entries=len(assignments),
            project=to_out(ForecastProjectOut, project_data),
            start_date=start_date,
            end_date=end_date,
        )
