"""Projects resource - list of active projects."""

from fastmcp import FastMCP
from fastmcp.resources.base import ResourceResult

from core.helpers.models import as_resource, to_out_list
from harvest.modules.projects.services.models import (
    HarvestProjectOut,
    HarvestProjectsOut,
)
from harvest.modules.projects.services.projects_service import fetch_projects


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.resource("harvest://projects", name="harvest_projects")
    async def projects_resource() -> ResourceResult:
        """List of active projects from Harvest.

        This resource provides a cached list of all active projects.
        Data is cached and auto-refreshes every 5 minutes.
        """
        projects = await fetch_projects(is_active=True)
        return as_resource(
            HarvestProjectsOut(
                projects=to_out_list(HarvestProjectOut, projects),
                total_entries=len(projects),
            )
        )
