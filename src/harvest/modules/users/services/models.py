"""Pydantic response models for the Harvest users service."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from harvest.modules.clients.services.models import HarvestPaginationLinks
from harvest.modules.projects.services.models import (
    HarvestProjectOut,
    HarvestUserAssignmentOut,
)


class HarvestUser(BaseModel):
    """A Harvest user as returned by the v2 API.

    OpenAPI ref: ``#/components/schemas/User``.
    """

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    id: int
    first_name: str | None = None
    last_name: str | None = None
    email: str | None = None
    telephone: str | None = None
    timezone: str | None = None
    has_access_to_all_future_projects: bool | None = None
    is_contractor: bool | None = None
    is_active: bool | None = None
    weekly_capacity: int | None = None
    default_hourly_rate: float | None = None
    cost_rate: float | None = None
    roles: list[str] = Field(default_factory=list[str])
    access_roles: list[str] = Field(default_factory=list[str])
    avatar_url: str | None = None
    created_at: str | None = None
    updated_at: str | None = None


class HarvestUserOut(BaseModel):
    """LLM-facing projection of ``HarvestUser`` (curated fields only)."""

    model_config = ConfigDict(extra="ignore")

    id: int
    first_name: str | None = None
    last_name: str | None = None
    email: str | None = None
    is_active: bool | None = None
    is_contractor: bool | None = None
    roles: list[str] = Field(default_factory=list[str])
    access_roles: list[str] = Field(default_factory=list[str])
    weekly_capacity: int | None = None
    default_hourly_rate: float | None = None
    cost_rate: float | None = None
    avatar_url: str | None = None


class HarvestUsersOut(BaseModel):
    """Wrapper for list-of-users responses (``Users`` schema)."""

    model_config = ConfigDict(extra="ignore")

    users: list[HarvestUserOut] = Field(default_factory=list[HarvestUserOut])
    per_page: int | None = None
    total_pages: int | None = None
    total_entries: int | None = None
    next_page: int | None = None
    previous_page: int | None = None
    page: int | None = None
    links: HarvestPaginationLinks | None = None
    fetched_all_pages: bool = True


# ---------------------------------------------------------------------------
# Project assignment view returned by ``harvest_get_user_projects``.
# Each entry blends the full project + the user-assignment metadata.
# ---------------------------------------------------------------------------


class HarvestUserProjectEntry(BaseModel):
    """One ``{project, assignment}`` pair returned by user-projects."""

    model_config = ConfigDict(extra="ignore")

    project: HarvestProjectOut
    assignment: HarvestUserAssignmentOut


class HarvestUserProjectsOut(BaseModel):
    """Wrapper returned by ``harvest_get_user_projects``."""

    model_config = ConfigDict(extra="ignore")

    user_projects: list[HarvestUserProjectEntry] = Field(
        default_factory=list[HarvestUserProjectEntry]
    )
    total_entries: int = 0
    fetched_all_pages: bool = True
