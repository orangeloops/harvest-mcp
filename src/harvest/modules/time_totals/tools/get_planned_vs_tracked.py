"""Basic planned-vs-tracked comparison."""

from typing import Annotated

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from harvest.modules.time_totals.services.models import HarvestPlannedVsTrackedOut
from harvest.modules.time_totals.services.time_summary_service import (
    build_time_summary,
)


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_get_planned_vs_tracked",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"harvest", "time_totals"},
        timeout=30.0,
    )
    async def get_planned_vs_tracked(
        start_date: Annotated[
            str,
            Field(
                description="Start date in YYYY-MM-DD format.",
                pattern=r"^\d{4}-\d{2}-\d{2}$",
            ),
        ],
        end_date: Annotated[
            str,
            Field(
                description="End date in YYYY-MM-DD format.",
                pattern=r"^\d{4}-\d{2}-\d{2}$",
            ),
        ],
        user_id: Annotated[
            int | None,
            Field(
                description=(
                    "Optional Harvest user ID. Omit to use the authenticated user."
                ),
                ge=1,
            ),
        ] = None,
        user_name: Annotated[
            str | None,
            Field(
                description=("Optional Harvest user name. Must resolve to one user.")
            ),
        ] = None,
    ) -> HarvestPlannedVsTrackedOut:
        """Compare Forecast planned hours with Harvest tracked hours.

        This open source tool provides a basic single-user, single-date-range
        comparison. It does not include PTO-aware capacity, client/project
        filtering, multi-period grouping, or severity scoring.
        """
        try:
            result = await build_time_summary(
                start_date=start_date,
                end_date=end_date,
                user_id=user_id,
                user_name=user_name,
            )
            return HarvestPlannedVsTrackedOut.model_validate(result)
        except ValueError as exc:
            raise ToolError(str(exc)) from exc
