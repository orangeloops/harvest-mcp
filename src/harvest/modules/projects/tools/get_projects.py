"""List projects from Harvest."""

from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import to_out_list
from harvest.modules.projects.services.models import (
    HarvestProjectOut,
    HarvestProjectsOut,
)
from harvest.modules.projects.services.projects_service import fetch_projects


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_get_projects",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"harvest", "projects"},
        timeout=30.0,
    )
    async def get_projects(
        client_id: Annotated[
            int | None,
            Field(description="Filter by client ID.", ge=1),
        ] = None,
        is_active: Annotated[
            bool | None,
            Field(
                description=(
                    "Pass true to only return active projects and false to "
                    "return inactive projects."
                )
            ),
        ] = None,
    ) -> HarvestProjectsOut:
        """List projects with optional filtering."""
        projects = await fetch_projects(
            client_id=client_id, is_active=is_active, use_cache=True
        )
        return HarvestProjectsOut(
            projects=to_out_list(HarvestProjectOut, projects),
            total_entries=len(projects),
        )
