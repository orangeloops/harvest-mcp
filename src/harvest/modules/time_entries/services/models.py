"""Pydantic response models for the Harvest time-entries service.

OpenAPI refs:
  - ``#/components/schemas/TimeEntry``
  - ``#/components/schemas/TimeEntries``
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from harvest.modules.clients.services.models import (
    HarvestEmbeddedRef,
    HarvestPaginationLinks,
)
from harvest.modules.projects.services.models import (
    HarvestProjectRef,
    HarvestUserAssignment,
    HarvestUserRef,
)
from harvest.modules.tasks.services.models import HarvestTaskAssignment, HarvestTaskRef


class HarvestTimeEntryExternalReference(BaseModel):
    """``external_reference`` block embedded in a TimeEntry."""

    model_config = ConfigDict(extra="ignore")

    id: str | None = None
    group_id: str | None = None
    account_id: str | None = None
    permalink: str | None = None
    service: str | None = None
    service_icon_url: str | None = None


class HarvestTimeEntryInvoiceRef(BaseModel):
    """``invoice`` block embedded in a TimeEntry (``{id, number}``)."""

    model_config = ConfigDict(extra="ignore")

    id: int
    number: str | None = None


class HarvestTimeEntry(BaseModel):
    """A Harvest time entry as returned by the v2 API.

    OpenAPI ref: ``#/components/schemas/TimeEntry``.
    """

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    id: int
    spent_date: str | None = None
    user: HarvestUserRef | None = None
    user_assignment: HarvestUserAssignment | None = None
    client: HarvestEmbeddedRef | None = None
    project: HarvestProjectRef | None = None
    task: HarvestTaskRef | None = None
    task_assignment: HarvestTaskAssignment | None = None
    external_reference: HarvestTimeEntryExternalReference | None = None
    invoice: HarvestTimeEntryInvoiceRef | None = None
    hours: float | None = None
    hours_without_timer: float | None = None
    rounded_hours: float | None = None
    notes: str | None = None
    is_locked: bool | None = None
    locked_reason: str | None = None
    is_closed: bool | None = None
    approval_status: str | None = None
    is_billed: bool | None = None
    timer_started_at: str | None = None
    started_time: str | None = None
    ended_time: str | None = None
    is_running: bool | None = None
    billable: bool | None = None
    budgeted: bool | None = None
    billable_rate: float | None = None
    cost_rate: float | None = None
    created_at: str | None = None
    updated_at: str | None = None


class HarvestTimeEntryProjectOut(BaseModel):
    """Curated project block on ``HarvestTimeEntryOut`` (``{id, name, code}``)."""

    model_config = ConfigDict(extra="ignore")

    id: int
    name: str | None = None
    code: str | None = None


class HarvestTimeEntryOut(BaseModel):
    """LLM-facing projection of ``HarvestTimeEntry``."""

    model_config = ConfigDict(extra="ignore")

    id: int
    spent_date: str | None = None
    user: HarvestUserRef | None = None
    client: HarvestEmbeddedRef | None = None
    project: HarvestTimeEntryProjectOut | None = None
    task: HarvestTaskRef | None = None
    hours: float | None = None
    rounded_hours: float | None = None
    notes: str | None = None
    is_running: bool | None = None
    billable: bool | None = None
    is_closed: bool | None = None
    is_billed: bool | None = None
    is_locked: bool | None = None
    locked_reason: str | None = None


class HarvestTimeEntriesOut(BaseModel):
    """Wrapper for list-of-time-entries responses (``TimeEntries`` schema)."""

    model_config = ConfigDict(extra="ignore")

    time_entries: list[HarvestTimeEntryOut] = Field(
        default_factory=list[HarvestTimeEntryOut]
    )
    per_page: int | None = None
    total_pages: int | None = None
    total_entries: int | None = None
    next_page: int | None = None
    previous_page: int | None = None
    page: int | None = None
    links: HarvestPaginationLinks | None = None
    fetched_all_pages: bool = True
