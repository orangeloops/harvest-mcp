"""Get project details from Harvest."""

from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import to_out
from harvest.modules.projects.handlers.resolve_project import resolve_project
from harvest.modules.projects.services.models import HarvestProjectOut


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_get_project_details",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"harvest", "projects"},
        timeout=30.0,
    )
    async def get_project_details(
        project_id: Annotated[
            int | None,
            Field(description="Harvest project ID.", ge=1),
        ] = None,
        project_name: Annotated[
            str | None,
            Field(description="Project name (partial match, case-insensitive)."),
        ] = None,
    ) -> HarvestProjectOut:
        """Get detailed information about a specific project by name or ID.

        Raises:
            ToolError: If a name lookup returns no matches or multiple
                ambiguous matches.
        """
        project = await resolve_project(project_id, project_name)
        return to_out(HarvestProjectOut, project)
