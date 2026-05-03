"""Get projects assigned to a Harvest user."""

from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import to_out
from harvest.modules.projects.services.models import (
    HarvestProject,
    HarvestProjectOut,
    HarvestUserAssignment,
    HarvestUserAssignmentOut,
)
from harvest.modules.users.handlers.resolve_user import resolve_user
from harvest.modules.users.services.models import (
    HarvestUserProjectEntry,
    HarvestUserProjectsOut,
)
from harvest.modules.users.services.users_service import (
    fetch_user_projects,
)


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_get_user_projects",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"harvest", "users"},
        timeout=30.0,
    )
    async def get_user_projects(
        user_id: Annotated[
            int | None,
            Field(description="Harvest user ID.", ge=1),
        ] = None,
        user_name: Annotated[
            str | None,
            Field(description="User name (partial match, case-insensitive)."),
        ] = None,
        is_active: Annotated[
            bool | None,
            Field(description="Filter active/inactive memberships; omit for all."),
        ] = None,
        updated_since: Annotated[
            str | None,
            Field(
                description=(
                    "Only return entries updated after this ISO 8601 datetime "
                    "(e.g. 2024-01-15T10:30:00Z)."
                )
            ),
        ] = None,
    ) -> HarvestUserProjectsOut:
        """List projects where a specific Harvest user is a member.

        Use this tool when the user asks what projects someone is working
        on, for example: user projects, my projects, projects for a
        person, or which projects a team member belongs to.

        This is the inverse of ``harvest_get_project_members`` which
        returns users for a given project.

        Raises:
            ToolError: If name lookup returns no matches or multiple
                ambiguous matches.
        """
        user = await resolve_user(user_id, user_name)

        results = await fetch_user_projects(
            user.id, is_active=is_active, updated_since=updated_since
        )
        entries: list[HarvestUserProjectEntry] = []
        for entry in results:
            project_payload = entry.get("project") or {}
            assignment_payload = entry.get("assignment") or {}
            project_rich = HarvestProject.model_validate(project_payload)
            assignment_rich = HarvestUserAssignment.model_validate(assignment_payload)
            entries.append(
                HarvestUserProjectEntry(
                    project=to_out(HarvestProjectOut, project_rich),
                    assignment=to_out(HarvestUserAssignmentOut, assignment_rich),
                )
            )
        return HarvestUserProjectsOut(
            user_projects=entries,
            total_entries=len(entries),
        )
