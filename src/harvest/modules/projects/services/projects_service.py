"""Project data access with cache support.

Returns Pydantic models — see ``services/models.py``. The cache layer
keeps storing raw API dicts.
"""

from __future__ import annotations

import asyncio
from typing import Any

from fastmcp.exceptions import ToolError

from core.api.pagination import fetch_all_pages
from core.helpers.models import parse_list, parse_one
from harvest.api import harvest_request
from harvest.modules.projects.cache.project_user_assignments_cache import (
    get_cached_project_user_assignments,
    set_cached_project_user_assignments,
)
from harvest.modules.projects.cache.projects_cache import (
    get_cached_projects,
    set_cached_projects,
)
from harvest.modules.projects.services.models import (
    HarvestProject,
    HarvestUserAssignment,
)
from harvest.modules.users.services.users_service import find_user_by_id


def _project_client_id(project: dict[str, Any]) -> int | None:
    """Return the owning client id from a raw project dict (top-level or nested)."""
    return project.get("client_id") or (project.get("client") or {}).get("id")


async def fetch_projects(
    client_id: int | None = None,
    is_active: bool | None = None,
    use_cache: bool = True,
) -> list[HarvestProject]:
    """List projects with optional filtering, using cache when available."""
    raw_projects = await _fetch_raw_projects(use_cache=use_cache)

    if client_id is not None:
        raw_projects = [p for p in raw_projects if _project_client_id(p) == client_id]
    if is_active is not None:
        raw_projects = [p for p in raw_projects if p.get("is_active") is is_active]

    return parse_list(HarvestProject, raw_projects)


async def _fetch_raw_projects(use_cache: bool = True) -> list[dict[str, Any]]:
    """Load deduplicated raw project dicts from cache or the Harvest API."""
    if use_cache:
        cached = await get_cached_projects(client_id=None, is_active=None)
        if cached is not None:
            return cached

    projects: list[dict[str, Any]] = []
    for active_flag in ("true", "false"):
        response = await fetch_all_pages(
            harvest_request, "projects", "projects", {"is_active": active_flag}
        )
        projects.extend(response.get("projects", []))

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
) -> HarvestProject:
    """Find a project by ID. Raises ``ToolError`` if not found."""
    raw_projects = await _fetch_raw_projects(use_cache=use_cache)
    if isinstance(project_id, str) and project_id.isdigit():
        project_id = int(project_id)

    for project in raw_projects:
        if project.get("id") == project_id:
            return parse_one(HarvestProject, project)

    raise ToolError(f"No project found with ID: {project_id}")


async def find_project_by_name(name: str, use_cache: bool = True) -> HarvestProject:
    """Find a project by name. Raises ``ToolError`` if not found or ambiguous."""
    from core.helpers.name_resolver import resolve_by_name

    projects = await fetch_projects(use_cache=use_cache)
    return resolve_by_name(
        projects,
        name,
        entity_type="project",
        match_fields=["name"],
        format_item=lambda p: (
            f"{p.name} (ID: {p.id}"
            f"{', Client: ' + (p.client.name or '') if p.client else ''})"
        ),
    )


async def fetch_project_user_assignments(
    project_id: int,
    is_active: bool | None = None,
    use_cache: bool = True,
) -> list[HarvestUserAssignment]:
    """Fetch all user assignments for a project, enriched with full user details.

    Returns ``HarvestUserAssignment`` instances; each one carries the
    raw nested ``user`` dict in its ``user`` field — tools project that
    down using the ``USER_FIELDS`` set.
    """
    if use_cache:
        cached = await get_cached_project_user_assignments(project_id, is_active)
        if cached is not None:
            return parse_list(HarvestUserAssignment, cached)

    params: dict[str, str] = {}
    if is_active is not None:
        params["is_active"] = "true" if is_active else "false"

    response = await fetch_all_pages(
        harvest_request,
        f"projects/{project_id}/user_assignments",
        "user_assignments",
        params,
    )

    assignments = response.get("user_assignments", [])

    from harvest.modules.users.services.users_service import fetch_users

    await fetch_users(use_cache=True)

    async def _build_entry(assignment: dict[str, Any]) -> dict[str, Any]:
        """Replace stub user payload with the full Harvest user record."""
        user_id = (assignment.get("user") or {}).get("id")
        if user_id is None:
            return assignment
        full_user = await find_user_by_id(user_id)
        return {**assignment, "user": full_user.model_dump(mode="json")}

    results = list(await asyncio.gather(*[_build_entry(a) for a in assignments]))
    await set_cached_project_user_assignments(project_id, is_active, results)
    return parse_list(HarvestUserAssignment, results)
