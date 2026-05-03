"""Project identity resolution for Forecast project tools."""

from __future__ import annotations

from fastmcp.exceptions import ToolError

from forecast.modules.projects.services.models import ForecastProject
from forecast.modules.projects.services.projects_service import (
    find_project_by_id,
    find_project_by_name,
)


async def resolve_project(
    project_id: int | None,
    project_name: str | None,
) -> ForecastProject:
    """Return the project matching ``project_id`` or ``project_name``.

    Raises:
        ToolError: When neither argument is provided, when both are
            provided, when no match is found, or when the name resolves
            to multiple projects.
    """
    if project_id is not None and project_name is not None:
        raise ToolError("Provide either project_id or project_name, not both.")
    if project_id is None and project_name is None:
        raise ToolError("Either project_id or project_name is required.")

    if project_name is not None:
        return await find_project_by_name(project_name)

    assert project_id is not None  # narrowing for pyright
    return await find_project_by_id(project_id)
