"""List tasks from Harvest."""

from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import to_out_list
from harvest.modules.tasks.services.models import HarvestTaskOut, HarvestTasksOut
from harvest.modules.tasks.services.tasks_service import fetch_tasks


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_get_tasks",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"harvest", "tasks"},
        timeout=30.0,
    )
    async def get_tasks(
        is_active: Annotated[
            bool | None,
            Field(
                description=(
                    "Pass true to only return active tasks and false to "
                    "return inactive tasks."
                )
            ),
        ] = None,
    ) -> HarvestTasksOut:
        """List all tasks with optional filtering."""
        tasks = await fetch_tasks(is_active=is_active)
        return HarvestTasksOut(
            tasks=to_out_list(HarvestTaskOut, tasks),
            total_entries=len(tasks),
        )
