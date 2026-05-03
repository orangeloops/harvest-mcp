"""Pydantic response models for Harvest time-total reports."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from harvest.modules.clients.services.models import HarvestPaginationLinks


class HarvestTimeTotalRow(BaseModel):
    """A single row in a Harvest time-totals report.

    Mirrors ``TimeReportsResult`` from the OpenAPI: each report variant
    (``team``, ``clients``, ``projects``, ``tasks``) populates a subset
    of these fields, hence everything is optional.
    """

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    client_id: int | None = None
    client_name: str | None = None
    project_id: int | None = None
    project_name: str | None = None
    task_id: int | None = None
    task_name: str | None = None
    user_id: int | None = None
    user_name: str | None = None
    weekly_capacity: int | None = None
    avatar_url: str | None = None
    is_contractor: bool | None = None
    total_hours: float | None = None
    billable_hours: float | None = None
    currency: str | None = None
    billable_amount: float | None = None


class HarvestTimeTotalsOut(BaseModel):
    """Wrapper for ``TimeReportsResults`` (paginated list of rows).

    The ``warning`` field is an augmentation used by tools
    like ``harvest_get_time_total_by_tasks`` to flag known data
    limitations to the LLM (e.g. shared tasks).
    """

    model_config = ConfigDict(extra="ignore")

    results: list[HarvestTimeTotalRow] = Field(
        default_factory=list[HarvestTimeTotalRow]
    )
    per_page: int | None = None
    total_pages: int | None = None
    total_entries: int | None = None
    next_page: int | None = None
    previous_page: int | None = None
    page: int | None = None
    links: HarvestPaginationLinks | None = None
    fetched_all_pages: bool = True
    warning: str | None = None


class HarvestPlannedVsTrackedOut(BaseModel):
    """Basic planned-vs-tracked comparison for one user and date range."""

    model_config = ConfigDict(extra="ignore")

    start_date: str
    end_date: str
    harvest_user_id: int
    forecast_user_id: int
    user_name: str
    planned_hours: float
    tracked_hours: float
    delta_hours: float
    assignment_count: int


class HarvestMultiFilterFilters(BaseModel):
    """Echo of the filters applied to a multi-filter aggregate query."""

    model_config = ConfigDict(extra="ignore")

    start_date: str | None = None
    end_date: str | None = None
    user_id: int | None = None
    client_id: int | None = None
    project_id: int | None = None


class HarvestMultiFilterTotalsOut(BaseModel):
    """Aggregate totals returned by ``harvest_get_time_total_multi_filter``."""

    model_config = ConfigDict(extra="ignore")

    billable_hours: float | None = None
    non_billable_hours: float | None = None
    total_hours: float | None = None
    filters: HarvestMultiFilterFilters = Field(
        default_factory=HarvestMultiFilterFilters
    )
