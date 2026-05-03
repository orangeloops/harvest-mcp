"""Stop timer for a time entry."""

from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import to_out
from harvest.modules.time_entries.services.models import (
    HarvestTimeEntryOut,
)
from harvest.modules.time_entries.services.time_entries_service import (
    stop_timer as stop_timer_service,
)


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_stop_timer",
        annotations=ToolAnnotations(
            readOnlyHint=False,
            destructiveHint=True,
            idempotentHint=True,
            openWorldHint=True,
        ),
        tags={"harvest", "time_entries"},
        timeout=30.0,
    )
    async def stop_timer(
        time_entry_id: Annotated[
            int,
            Field(description="The ID of the running time entry to stop.", ge=1),
        ],
    ) -> HarvestTimeEntryOut:
        """Stop a running timer."""
        entry = await stop_timer_service(time_entry_id)
        return to_out(HarvestTimeEntryOut, entry)
