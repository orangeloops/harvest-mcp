"""Service logic for task totals scoped to a Harvest project."""

from __future__ import annotations

from typing import Any

from core.api.pagination import fetch_all_pages
from harvest.api import harvest_request
from harvest.modules.tasks.services.tasks_service import fetch_tasks
from harvest.modules.time_entries.services.time_entries_service import (
    fetch_time_entries_response,
)
from harvest.modules.time_totals.helpers.time_totals_helper import fetch_time_totals
from harvest.modules.time_totals.services.models import HarvestTimeTotalsOut


async def build_project_task_totals(
    *,
    project_id: int,
    start_date: str,
    end_date: str,
    include_fixed_fee: bool,
    fetch_all: bool,
) -> HarvestTimeTotalsOut:
    """Build task totals for one project."""
    assignments = await fetch_all_pages(
        harvest_request,
        f"projects/{project_id}/task_assignments",
        "task_assignments",
    )
    task_ids = {
        task_id
        for assignment in assignments.get("task_assignments", [])
        if assignment.get("task")
        if (task_id := assignment.get("task", {}).get("id")) is not None
    }

    if not task_ids:
        return HarvestTimeTotalsOut(results=[], total_entries=0, fetched_all_pages=True)

    tasks = await fetch_tasks(use_cache=True)
    task_is_default = {task.id: task.is_default for task in tasks}
    common_task_ids = {
        task_id for task_id in task_ids if task_is_default.get(task_id) is True
    }

    response = await fetch_time_totals(
        report_type="tasks",
        start_date=start_date,
        end_date=end_date,
        include_fixed_fee=include_fixed_fee,
        fetch_all=fetch_all,
    )

    results = [
        item for item in response.get("results", []) if item.get("task_id") in task_ids
    ]

    # Common tasks (is_default) can appear across projects; recompute them
    # from project-scoped time entries to avoid using global task totals.
    if common_task_ids:
        totals_by_task = await _common_task_totals(
            project_id=project_id,
            start_date=start_date,
            end_date=end_date,
            fetch_all=fetch_all,
            common_task_ids=common_task_ids,
        )
        results = [
            _merge_common_task_totals(item, common_task_ids, totals_by_task)
            for item in results
        ]

    filtered_response = dict(response)
    filtered_response["results"] = results
    filtered_response["total_entries"] = len(results)
    filtered_response["fetched_all_pages"] = bool(fetch_all)
    filtered_response["warning"] = (
        "Tasks can be shared across projects. Totals for project-specific tasks "
        "come from the Time Reports API, while common tasks (is_default) are "
        "calculated from time entries within this project."
    )

    return HarvestTimeTotalsOut.model_validate(filtered_response)


async def _common_task_totals(
    *,
    project_id: int,
    start_date: str,
    end_date: str,
    fetch_all: bool,
    common_task_ids: set[int],
) -> dict[int, dict[str, float]]:
    """Return project-scoped totals for shared/default tasks."""
    time_entries_response = await fetch_time_entries_response(
        {
            "project_id": str(project_id),
            "from": start_date,
            "to": end_date,
        },
        fetch_all=fetch_all,
    )

    totals_by_task: dict[int, dict[str, float]] = {}
    for entry in time_entries_response.get("time_entries", []):
        entry_task = entry.get("task", {})
        entry_task_id = entry_task.get("id")
        if entry_task_id not in common_task_ids:
            continue
        total = totals_by_task.setdefault(
            entry_task_id,
            {
                "total_hours": 0.0,
                "billable_hours": 0.0,
                "billable_amount": 0.0,
            },
        )
        hours = float(entry.get("hours") or 0)
        total["total_hours"] += hours
        if entry.get("billable") is True:
            total["billable_hours"] += hours
            rate = entry.get("billable_rate")
            if rate is not None:
                total["billable_amount"] += hours * float(rate)

    return totals_by_task


def _merge_common_task_totals(
    item: dict[str, Any],
    common_task_ids: set[int],
    totals_by_task: dict[int, dict[str, float]],
) -> dict[str, Any]:
    """Override global totals with project-scoped totals for common tasks."""
    task_id = item.get("task_id")
    if task_id not in common_task_ids:
        return item

    totals = totals_by_task.get(
        task_id,
        {
            "total_hours": 0.0,
            "billable_hours": 0.0,
            "billable_amount": 0.0,
        },
    )
    merged = dict(item)
    merged["total_hours"] = totals["total_hours"]
    merged["billable_hours"] = totals["billable_hours"]
    merged["billable_amount"] = totals["billable_amount"]
    return merged
