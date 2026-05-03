"""Projects resource - list of active projects (Forecast)."""

from fastmcp import FastMCP
from fastmcp.resources.base import ResourceResult

from core.helpers.models import as_resource, to_out_list
from forecast.modules.projects.services.models import (
    ForecastProjectOut,
    ForecastProjectsOut,
)
from forecast.modules.projects.services.projects_service import fetch_projects


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.resource("forecast://projects", name="forecast_projects")
    async def projects_resource() -> ResourceResult:
        """List of active projects from Forecast."""
        projects = await fetch_projects(is_active=True)
        return as_resource(
            ForecastProjectsOut(
                projects=to_out_list(ForecastProjectOut, projects),
                total_entries=len(projects),
            )
        )
