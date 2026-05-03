"""Create time entry in Harvest."""

from typing import Annotated

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import to_out
from harvest.modules.time_entries.services.models import (
    HarvestTimeEntryOut,
)
from harvest.modules.time_entries.services.time_entries_service import (
    create_time_entry as create_time_entry_service,
)


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_create_time_entry",
        annotations=ToolAnnotations(
            readOnlyHint=False,
            destructiveHint=False,
            idempotentHint=False,
            openWorldHint=True,
        ),
        tags={"harvest", "time_entries"},
        timeout=30.0,
    )
    async def create_time_entry(
        project_id: Annotated[
            int,
            Field(
                description="The ID of the project to associate with the time entry.",
                ge=1,
            ),
        ],
        task_id: Annotated[
            int,
            Field(
                description="The ID of the task to associate with the time entry.",
                ge=1,
            ),
        ],
        spent_date: Annotated[
            str,
            Field(
                description="The date when the time was spent (YYYY-MM-DD).",
                pattern=r"^\d{4}-\d{2}-\d{2}$",
            ),
        ],
        hours: Annotated[
            float,
            Field(
                description="The number of hours spent (must be > 0 and <= 24).",
                gt=0,
                le=24,
            ),
        ],
        notes: Annotated[
            str | None,
            Field(
                description="Optional notes about the time entry.",
                max_length=4000,
            ),
        ] = None,
    ) -> HarvestTimeEntryOut:
        """Create a new time entry."""
        from core.helpers.validation import (
            validate_date,
            validate_positive_int,
            validate_positive_number,
        )

        try:
            validate_positive_int(project_id, "project_id")
            validate_positive_int(task_id, "task_id")
            validate_date(spent_date, "spent_date")
            validate_positive_number(hours, "hours")
        except ValueError as exc:
            raise ToolError(str(exc)) from exc

        entry = await create_time_entry_service(
            project_id=project_id,
            task_id=task_id,
            spent_date=spent_date,
            hours=hours,
            notes=notes,
        )
        return to_out(HarvestTimeEntryOut, entry)
