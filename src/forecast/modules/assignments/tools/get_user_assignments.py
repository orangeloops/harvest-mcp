"""List user assignments from Forecast."""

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
    ForecastAssignmentsByUserOut,
)
from forecast.modules.users.handlers.resolve_user import resolve_user
from forecast.modules.users.services.models import ForecastUserOut


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="forecast_get_user_assignments",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"forecast", "assignments"},
        timeout=30.0,
    )
    async def get_user_assignments(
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
        user_id: Annotated[
            int | None,
            Field(description="Forecast user ID.", ge=1),
        ] = None,
        user_name: Annotated[
            str | None,
            Field(description="User name (partial match, case-insensitive)."),
        ] = None,
        state: Annotated[
            str | None,
            Field(
                description=(
                    "Optional assignment state filter (for example ``active``)."
                )
            ),
        ] = None,
    ) -> ForecastAssignmentsByUserOut:
        """List active assignments for a user within a date range.

        Shows what projects and tasks a specific person is scheduled to
        work on during the given period. Assignments are displayed on a
        daily basis.
        """
        if not start_date or not end_date:
            raise ToolError("start_date and end_date are required")

        user_data = await resolve_user(user_id, user_name)

        raw = await fetch_assignments(
            source="user",
            source_id=user_data.id,
            start_date=start_date,
            end_date=end_date,
            state=state,
        )
        assignments = parse_list(ForecastAssignment, raw)

        return ForecastAssignmentsByUserOut(
            assignments=to_out_list(ForecastAssignmentOut, assignments),
            total_entries=len(assignments),
            user=to_out(ForecastUserOut, user_data),
            start_date=start_date,
            end_date=end_date,
        )
