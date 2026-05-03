"""Task identity resolution for Harvest task tools.

The tasks service ships only a by-id lookup; name resolution is built
on the spot from the cached task list using the shared
``resolve_by_name`` helper.
"""

from __future__ import annotations

from fastmcp.exceptions import ToolError

from core.helpers.name_resolver import resolve_by_name
from harvest.modules.tasks.services.models import HarvestTask
from harvest.modules.tasks.services.tasks_service import (
    fetch_tasks,
    find_task_by_id,
)


async def _find_task_by_name(name: str) -> HarvestTask:
    """Resolve a task by case-insensitive name against the cached task list."""
    tasks = await fetch_tasks()
    return resolve_by_name(
        tasks,
        name,
        entity_type="task",
        match_fields=["name"],
        format_item=lambda t: f"{t.name} (ID: {t.id})",
    )


async def resolve_task(
    task_id: int | None,
    task_name: str | None,
) -> HarvestTask:
    """Return the task matching ``task_id`` or ``task_name``.

    Raises:
        ToolError: When neither argument is provided, when both are
            provided, when no match is found, or when the name resolves
            to multiple tasks.
    """
    if task_id is not None and task_name is not None:
        raise ToolError("Provide either task_id or task_name, not both.")
    if task_id is None and task_name is None:
        raise ToolError("Either task_id or task_name is required.")

    if task_name is not None:
        return await _find_task_by_name(task_name)

    assert task_id is not None  # narrowing for pyright
    return await find_task_by_id(task_id)
