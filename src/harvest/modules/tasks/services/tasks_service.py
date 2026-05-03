"""Task data access with cache support.

Returns Pydantic models — see ``services/models.py``. The cache layer
keeps storing raw API dicts.
"""

from __future__ import annotations

from typing import Any

from fastmcp.exceptions import ToolError

from core.api.pagination import fetch_all_pages
from core.helpers.models import parse_list, parse_one
from harvest.api import harvest_request
from harvest.modules.tasks.cache.tasks_cache import (
    get_cached_tasks,
    set_cached_tasks,
)
from harvest.modules.tasks.services.models import (
    HarvestTask,
    HarvestTaskAssignment,
)


async def fetch_tasks(
    is_active: bool | None = None, use_cache: bool = True
) -> list[HarvestTask]:
    """List tasks with optional filtering, using cache when available."""
    raw_tasks = await _fetch_raw_tasks(use_cache=use_cache)

    if is_active is not None:
        raw_tasks = [t for t in raw_tasks if t.get("is_active") is is_active]

    return parse_list(HarvestTask, raw_tasks)


async def _fetch_raw_tasks(use_cache: bool = True) -> list[dict[str, Any]]:
    """Load deduplicated raw task dicts from cache or the Harvest API."""
    if use_cache:
        cached = await get_cached_tasks(is_active=None)
        if cached is not None:
            return cached

    tasks: list[dict[str, Any]] = []
    for active_flag in ("true", "false"):
        params = {"is_active": active_flag}
        response = await fetch_all_pages(harvest_request, "tasks", "tasks", params)
        tasks.extend(response.get("tasks", []))

    tasks_by_id: dict[int, dict[str, Any]] = {}
    for task in tasks:
        task_id = task.get("id")
        if task_id is not None:
            tasks_by_id[task_id] = task

    deduped = list(tasks_by_id.values())
    await set_cached_tasks(deduped)
    return deduped


async def find_task_by_id(task_id: int | str, use_cache: bool = True) -> HarvestTask:
    """Find a task by ID. Raises ``ToolError`` if not found."""
    raw_tasks = await _fetch_raw_tasks(use_cache=use_cache)
    if isinstance(task_id, str) and task_id.isdigit():
        task_id = int(task_id)

    for task in raw_tasks:
        if task.get("id") == task_id:
            return parse_one(HarvestTask, task)

    raise ToolError(f"No task found with ID: {task_id}")


async def fetch_project_task_assignments(
    project_id: int,
) -> list[HarvestTaskAssignment]:
    """Fetch all task assignments for a project (active + inactive)."""
    assignments: list[dict[str, Any]] = []
    for active_flag in ("true", "false"):
        response = await fetch_all_pages(
            harvest_request,
            f"projects/{project_id}/task_assignments",
            "task_assignments",
            {"is_active": active_flag},
        )
        assignments.extend(response.get("task_assignments", []))

    assignments_by_id: dict[int, dict[str, Any]] = {}
    for assignment in assignments:
        assignment_id = assignment.get("id")
        if assignment_id is not None:
            assignments_by_id[assignment_id] = assignment

    return parse_list(HarvestTaskAssignment, list(assignments_by_id.values()))
