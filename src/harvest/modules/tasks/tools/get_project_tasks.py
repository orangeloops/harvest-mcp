"""List task assignments for a specific project."""

from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import to_out_list
from harvest.modules.projects.handlers.resolve_project import resolve_project
from harvest.modules.tasks.services.models import (
    HarvestProjectTasksOut,
    HarvestTaskAssignmentOut,
)
from harvest.modules.tasks.services.tasks_service import (
    fetch_project_task_assignments,
)


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_get_project_tasks",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"harvest", "tasks"},
        timeout=30.0,
    )
    async def get_project_tasks(
        project_id: Annotated[
            int | None,
            Field(description="The project ID.", ge=1),
        ] = None,
        project_name: Annotated[
            str | None,
            Field(description="The project name (partial match, case-insensitive)."),
        ] = None,
    ) -> HarvestProjectTasksOut:
        """List task assignments for a project."""
        project = await resolve_project(project_id, project_name)

        assignments = await fetch_project_task_assignments(project.id)
        return HarvestProjectTasksOut(
            task_assignments=to_out_list(HarvestTaskAssignmentOut, assignments),
            total_entries=len(assignments),
        )
