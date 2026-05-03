"""Get project members and users from Harvest."""

from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import to_out_list
from harvest.modules.projects.handlers.resolve_project import resolve_project
from harvest.modules.projects.services.models import (
    HarvestProjectMembersOut,
    HarvestUserAssignmentOut,
)
from harvest.modules.projects.services.projects_service import (
    fetch_project_user_assignments,
)


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_get_project_members",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"harvest", "projects"},
        timeout=30.0,
    )
    async def get_project_members(
        project_id: Annotated[
            int | None,
            Field(description="Harvest project ID.", ge=1),
        ] = None,
        project_name: Annotated[
            str | None,
            Field(description="Project name (partial match, case-insensitive)."),
        ] = None,
        is_active: Annotated[
            bool | None,
            Field(description="Filter active/inactive members; no value means all."),
        ] = None,
    ) -> HarvestProjectMembersOut:
        """List project members or users for a Harvest project.

        Use this tool when the user asks who belongs to a project, for example:
        members, team members, project users, people in a project,
        or project roster.

        This tool is focused on people linked to the project. It is not
        intended for date-range planning queries about assignment workload.

        Raises:
            ToolError: If name lookup returns no matches or multiple
                ambiguous matches.
        """
        project = await resolve_project(project_id, project_name)

        assignments = await fetch_project_user_assignments(
            project.id, is_active=is_active
        )
        return HarvestProjectMembersOut(
            members=to_out_list(HarvestUserAssignmentOut, assignments),
            total_entries=len(assignments),
        )
