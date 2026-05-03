"""Project data access with cache support.

Returns Pydantic models — see ``services/models.py``. The cache layer
keeps storing raw API dicts.
"""

from __future__ import annotations

from typing import Any

from fastmcp.exceptions import ToolError

from core.api.pagination import fetch_all_pages
from core.helpers.models import parse_list, parse_one
from forecast.api import forecast_request
from forecast.modules.projects.cache.projects_cache import (
    get_cached_projects,
    set_cached_projects,
)
from forecast.modules.projects.services.models import ForecastProject


def _project_client_id(project: dict[str, Any]) -> int | None:
    """Return the owning client id from a project payload (flat or nested)."""
    return project.get("client_id") or (project.get("client") or {}).get("id")


def _is_project_active(project: dict[str, Any]) -> bool:
    """A project is active if it has not been archived (per Forecast API)."""
    return not bool(project.get("archived"))


async def fetch_projects(
    client_id: int | None = None,
    is_active: bool | None = None,
    use_cache: bool = True,
) -> list[ForecastProject]:
    """List projects with optional filtering, using cache when available."""
    raw_projects = await _fetch_raw_projects(use_cache=use_cache)

    if client_id is not None:
        raw_projects = [p for p in raw_projects if _project_client_id(p) == client_id]
    if is_active is not None:
        raw_projects = [p for p in raw_projects if _is_project_active(p) is is_active]

    return parse_list(ForecastProject, raw_projects)


async def _fetch_raw_projects(use_cache: bool = True) -> list[dict[str, Any]]:
    """Load raw project dicts from cache or the Forecast API, deduplicated by id."""
    if use_cache:
        cached = await get_cached_projects(client_id=None, is_active=None)
        if cached is not None:
            return cached

    response = await fetch_all_pages(forecast_request, "projects", "projects")
    projects = response.get("projects", [])

    projects_by_id: dict[int, dict[str, Any]] = {}
    for project in projects:
        project_id = project.get("id")
        if project_id is not None:
            projects_by_id[project_id] = project

    deduped = list(projects_by_id.values())
    await set_cached_projects(deduped)
    return deduped


async def find_project_by_id(
    project_id: int | str, use_cache: bool = True
) -> ForecastProject:
    """Find a project by ID. Raises ``ToolError`` if not found."""
    raw_projects = await _fetch_raw_projects(use_cache=use_cache)
    if isinstance(project_id, str) and project_id.isdigit():
        project_id = int(project_id)

    for project in raw_projects:
        if project.get("id") == project_id:
            return parse_one(ForecastProject, project)

    raise ToolError(f"No project found with ID: {project_id}")


async def find_project_by_name(name: str, use_cache: bool = True) -> ForecastProject:
    """Find a project by name. Raises ``ToolError`` if not found or ambiguous."""
    from core.helpers.name_resolver import resolve_by_name

    projects = await fetch_projects(use_cache=use_cache)
    return resolve_by_name(
        projects,
        name,
        entity_type="project",
        match_fields=["name"],
        format_item=lambda p: f"{p.name} (ID: {p.id}, Client ID: {p.client_id or '-'})",
    )


async def find_project_by_exact_name(
    name: str, use_cache: bool = True
) -> ForecastProject:
    """Find a project by exact name (case-insensitive)."""
    projects = await fetch_projects(use_cache=use_cache)

    name_lower = name.strip().lower()
    matches = [
        project
        for project in projects
        if (project.name or "").strip().lower() == name_lower
    ]

    if not matches:
        raise ToolError(f"No project found with exact name: {name}")

    if len(matches) > 1:
        listing = "\n".join(
            f"  - {m.name} (ID: {m.id}, Client ID: {m.client_id or '-'})"
            for m in matches
        )
        raise ToolError(
            f"Multiple projects found with exact name '{name}':\n{listing}\n"
            "Please disambiguate by project ID."
        )

    return matches[0]
