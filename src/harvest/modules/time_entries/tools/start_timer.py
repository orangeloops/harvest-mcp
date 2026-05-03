"""Start a new timer for a time entry."""

from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import to_out
from harvest.modules.time_entries.services.models import (
    HarvestTimeEntryOut,
)
from harvest.modules.time_entries.services.time_entries_service import (
    start_timer as start_timer_service,
)


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_start_timer",
        annotations=ToolAnnotations(
            readOnlyHint=False,
            destructiveHint=True,
            idempotentHint=False,
            openWorldHint=True,
        ),
        tags={"harvest", "time_entries"},
        timeout=30.0,
    )
    async def start_timer(
        project_id: Annotated[
            int,
            Field(description="ID of the project to attach the time entry to.", ge=1),
        ],
        task_id: Annotated[
            int,
            Field(description="ID of the task to attach the time entry to.", ge=1),
        ],
        notes: Annotated[
            str | None,
            Field(description="Optional notes about the time entry."),
        ] = None,
    ) -> HarvestTimeEntryOut:
        """Start a new timer."""
        entry = await start_timer_service(
            project_id=project_id,
            task_id=task_id,
            notes=notes,
        )
        return to_out(HarvestTimeEntryOut, entry)
