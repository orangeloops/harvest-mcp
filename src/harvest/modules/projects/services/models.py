"""Pydantic response models for the Harvest projects service.

Mirrors the official OpenAPI spec (``Project``, ``Projects``,
``UserAssignment``). All scalar fields are ``Optional`` because the
upstream spec marks every property as ``nullable: true``.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from harvest.modules.clients.services.models import HarvestPaginationLinks

# ---------------------------------------------------------------------------
# Embedded refs.
# ---------------------------------------------------------------------------


class HarvestProjectClient(BaseModel):
    """Client block embedded in a Project (``{id, name, currency}``)."""

    model_config = ConfigDict(extra="ignore")

    id: int
    name: str | None = None
    currency: str | None = None


class HarvestProjectRef(BaseModel):
    """Project block embedded in UserAssignment / TaskAssignment."""

    model_config = ConfigDict(extra="ignore")

    id: int
    name: str | None = None
    code: str | None = None


class HarvestUserRef(BaseModel):
    """User block embedded in UserAssignment, TimeEntry, etc. (``{id, name}``)."""

    model_config = ConfigDict(extra="ignore")

    id: int
    name: str | None = None


# ---------------------------------------------------------------------------
# Top-level entities.
# ---------------------------------------------------------------------------


class HarvestProject(BaseModel):
    """A Harvest project as returned by the v2 API.

    OpenAPI ref: ``#/components/schemas/Project``.
    """

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    id: int
    client: HarvestProjectClient | None = None
    name: str | None = None
    code: str | None = None
    is_active: bool | None = None
    is_billable: bool | None = None
    is_fixed_fee: bool | None = None
    bill_by: str | None = None
    hourly_rate: float | None = None
    budget_by: str | None = None
    budget_is_monthly: bool | None = None
    budget: float | None = None
    cost_budget: float | None = None
    cost_budget_include_expenses: bool | None = None
    notify_when_over_budget: bool | None = None
    over_budget_notification_percentage: float | None = None
    over_budget_notification_date: str | None = None
    show_budget_to_all: bool | None = None
    fee: float | None = None
    notes: str | None = None
    starts_on: str | None = None
    ends_on: str | None = None
    created_at: str | None = None
    updated_at: str | None = None


class HarvestProjectClientOut(BaseModel):
    """Curated nested client block on ``HarvestProjectOut`` (``{id, name}``)."""

    model_config = ConfigDict(extra="ignore")

    id: int
    name: str | None = None


class HarvestProjectOut(BaseModel):
    """LLM-facing projection of ``HarvestProject`` (curated fields only)."""

    model_config = ConfigDict(extra="ignore")

    id: int
    client: HarvestProjectClientOut | None = None
    name: str | None = None
    code: str | None = None
    is_active: bool | None = None
    is_billable: bool | None = None
    is_fixed_fee: bool | None = None
    bill_by: str | None = None
    budget_by: str | None = None
    budget_is_monthly: bool | None = None
    budget: float | None = None
    cost_budget: float | None = None
    hourly_rate: float | None = None
    fee: float | None = None
    notes: str | None = None
    starts_on: str | None = None
    ends_on: str | None = None


class HarvestProjectsOut(BaseModel):
    """Wrapper for list-of-projects responses (``Projects`` schema)."""

    model_config = ConfigDict(extra="ignore")

    projects: list[HarvestProjectOut] = Field(default_factory=list[HarvestProjectOut])
    per_page: int | None = None
    total_pages: int | None = None
    total_entries: int | None = None
    next_page: int | None = None
    previous_page: int | None = None
    page: int | None = None
    links: HarvestPaginationLinks | None = None
    fetched_all_pages: bool = True


class HarvestUserAssignment(BaseModel):
    """A ``UserAssignment`` row.

    OpenAPI ref: ``#/components/schemas/UserAssignment``.
    """

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    id: int
    project: HarvestProjectRef | None = None
    user: HarvestUserRef | None = None
    is_active: bool | None = None
    is_project_manager: bool | None = None
    use_default_rates: bool | None = None
    hourly_rate: float | None = None
    budget: float | None = None
    created_at: str | None = None
    updated_at: str | None = None


class HarvestUserAssignmentOut(BaseModel):
    """LLM-facing projection of ``HarvestUserAssignment``.

    Includes the resolved user payload (``HarvestUserRef``) so the LLM
    can identify the member without an extra round-trip.
    """

    model_config = ConfigDict(extra="ignore")

    id: int
    user: HarvestUserRef | None = None
    is_project_manager: bool | None = None
    is_active: bool | None = None
    hourly_rate: float | None = None
    budget: float | None = None


class HarvestProjectMembersOut(BaseModel):
    """Returned by ``harvest_get_project_members``."""

    model_config = ConfigDict(extra="ignore")

    members: list[HarvestUserAssignmentOut] = Field(
        default_factory=list[HarvestUserAssignmentOut]
    )
    total_entries: int = 0
    fetched_all_pages: bool = True
