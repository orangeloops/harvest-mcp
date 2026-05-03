"""Pydantic response models for the Forecast assignments service.

OpenAPI ref: ``#/components/schemas/Assignment``.

An *assignment* in Forecast represents a slice of work allocated to a
person on a project for a date range.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from forecast.modules.projects.services.models import ForecastProjectOut
from forecast.modules.users.services.models import ForecastUserOut


class ForecastAssignment(BaseModel):
    """A single assignment row."""

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    id: int
    project_id: int | None = None
    person_id: int | None = None
    placeholder_id: int | None = None
    start_date: str | None = None
    end_date: str | None = None
    allocation: int | None = None
    repeated_assignment_set_id: int | None = None
    active_on_days_off: bool | None = None
    notes: str | None = None
    updated_at: str | None = None
    updated_by_id: int | None = None


class ForecastAssignmentOut(BaseModel):
    """LLM-facing projection of ``ForecastAssignment``."""

    model_config = ConfigDict(extra="ignore")

    id: int
    project_id: int | None = None
    person_id: int | None = None
    placeholder_id: int | None = None
    start_date: str | None = None
    end_date: str | None = None
    allocation: int | None = None
    repeated_assignment_set_id: int | None = None
    active_on_days_off: bool | None = None
    notes: str | None = None


# ---------------------------------------------------------------------------
# Wrapper responses — Forecast itself returns ``{assignments: [...]}``;
# our tools augment it with the source entity (project/user)
# plus the queried date range so the LLM has full context.
# ---------------------------------------------------------------------------


class ForecastAssignmentsByProjectOut(BaseModel):
    """Returned by ``forecast_get_project_assignments``."""

    model_config = ConfigDict(extra="ignore")

    project: ForecastProjectOut
    assignments: list[ForecastAssignmentOut] = Field(
        default_factory=list[ForecastAssignmentOut]
    )
    total_entries: int = 0
    start_date: str | None = None
    end_date: str | None = None


class ForecastAssignmentsByUserOut(BaseModel):
    """Returned by ``forecast_get_user_assignments``."""

    model_config = ConfigDict(extra="ignore")

    user: ForecastUserOut
    assignments: list[ForecastAssignmentOut] = Field(
        default_factory=list[ForecastAssignmentOut]
    )
    total_entries: int = 0
    start_date: str | None = None
    end_date: str | None = None
