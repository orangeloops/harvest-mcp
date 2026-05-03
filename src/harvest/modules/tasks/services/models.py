"""Pydantic response models for the Harvest tasks service.

Mirrors the official OpenAPI spec (``Task``, ``Tasks``, ``TaskAssignment``).
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from harvest.modules.clients.services.models import HarvestPaginationLinks
from harvest.modules.projects.services.models import HarvestProjectRef


class HarvestTaskRef(BaseModel):
    """Task block embedded in TaskAssignment / TimeEntry (``{id, name}``)."""

    model_config = ConfigDict(extra="ignore")

    id: int
    name: str | None = None


class HarvestTask(BaseModel):
    """A Harvest task as returned by the v2 API.

    OpenAPI ref: ``#/components/schemas/Task``.
    """

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    id: int
    name: str | None = None
    billable_by_default: bool | None = None
    default_hourly_rate: float | None = None
    is_default: bool | None = None
    is_active: bool | None = None
    created_at: str | None = None
    updated_at: str | None = None


class HarvestTaskOut(BaseModel):
    """LLM-facing projection of ``HarvestTask`` (curated fields only)."""

    model_config = ConfigDict(extra="ignore")

    id: int
    name: str | None = None
    billable_by_default: bool | None = None
    default_hourly_rate: float | None = None
    is_active: bool | None = None


class HarvestTasksOut(BaseModel):
    """Wrapper for list-of-tasks responses (``Tasks`` schema)."""

    model_config = ConfigDict(extra="ignore")

    tasks: list[HarvestTaskOut] = Field(default_factory=list[HarvestTaskOut])
    per_page: int | None = None
    total_pages: int | None = None
    total_entries: int | None = None
    next_page: int | None = None
    previous_page: int | None = None
    page: int | None = None
    links: HarvestPaginationLinks | None = None
    fetched_all_pages: bool = True


class HarvestTaskAssignment(BaseModel):
    """A ``TaskAssignment`` row.

    OpenAPI ref: ``#/components/schemas/TaskAssignment``.
    """

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    id: int
    project: HarvestProjectRef | None = None
    task: HarvestTaskRef | None = None
    is_active: bool | None = None
    billable: bool | None = None
    hourly_rate: float | None = None
    budget: float | None = None
    created_at: str | None = None
    updated_at: str | None = None


class HarvestTaskAssignmentOut(BaseModel):
    """LLM-facing projection of ``HarvestTaskAssignment``."""

    model_config = ConfigDict(extra="ignore")

    id: int
    task: HarvestTaskRef | None = None
    is_active: bool | None = None
    billable: bool | None = None
    hourly_rate: float | None = None
    budget: float | None = None


class HarvestProjectTasksOut(BaseModel):
    """Returned by ``harvest_get_project_tasks``."""

    model_config = ConfigDict(extra="ignore")

    task_assignments: list[HarvestTaskAssignmentOut] = Field(
        default_factory=list[HarvestTaskAssignmentOut]
    )
    total_entries: int = 0
    fetched_all_pages: bool = True
