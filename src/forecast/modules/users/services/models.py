"""Pydantic response models for the Forecast users service.

OpenAPI ref: ``#/components/schemas/Person`` (note: the upstream entity
is called ``Person``; the public API endpoint and our wrapper use
``users``/``people`` interchangeably).
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, computed_field


class ForecastWorkingDays(BaseModel):
    """Per-day-of-week capacity flags embedded in a Person."""

    model_config = ConfigDict(extra="ignore")

    monday: bool | None = None
    tuesday: bool | None = None
    wednesday: bool | None = None
    thursday: bool | None = None
    friday: bool | None = None
    saturday: bool | None = None
    sunday: bool | None = None


class ForecastUser(BaseModel):
    """A Forecast person as returned by the API."""

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    id: int
    first_name: str | None = None
    last_name: str | None = None
    email: str | None = None
    login: str | None = None
    admin: bool | None = None
    archived: bool | None = None
    subscribed: bool | None = None
    avatar_url: str | None = None
    roles: list[str] = Field(default_factory=list[str])
    updated_at: str | None = None
    updated_by_id: int | None = None
    harvest_user_id: int | None = None
    weekly_capacity: int | None = None
    working_days: ForecastWorkingDays | None = None
    color_blind: bool | None = None
    personal_feed_token_id: int | None = None


class ForecastUserOut(BaseModel):
    """LLM-facing projection of ``ForecastUser`` (curated fields only).

    ``name`` and ``is_active`` are derived (Forecast only ships
    ``first_name``/``last_name`` and ``archived``); we surface the
    LLM-friendlier shape directly.
    """

    model_config = ConfigDict(extra="ignore")

    id: int
    first_name: str | None = None
    last_name: str | None = None
    email: str | None = None
    login: str | None = None
    admin: bool | None = None
    archived: bool | None = None
    avatar_url: str | None = None
    roles: list[str] = Field(default_factory=list[str])
    harvest_user_id: int | None = None
    weekly_capacity: int | None = None
    working_days: ForecastWorkingDays | None = None

    @computed_field
    @property
    def name(self) -> str | None:
        """Full name from ``first_name`` and ``last_name``, or None if both empty."""
        first = (self.first_name or "").strip()
        last = (self.last_name or "").strip()
        full = f"{first} {last}".strip()
        return full or None

    @computed_field
    @property
    def is_active(self) -> bool | None:
        """True when the user is not archived; None if ``archived`` is unknown."""
        if self.archived is None:
            return None
        return not self.archived


class ForecastUsersOut(BaseModel):
    """Wrapper for list-of-users responses.

    Forecast does not paginate; ``total_entries`` and ``fetched_all_pages``
    are local augmentations to surface the row count to the LLM.
    """

    model_config = ConfigDict(extra="ignore")

    users: list[ForecastUserOut] = Field(default_factory=list[ForecastUserOut])
    total_entries: int = 0
    fetched_all_pages: bool = True


class ForecastUserCapacityProfile(BaseModel):
    """Capacity breakdown embedded inside ``ForecastUserCapacityOut``."""

    model_config = ConfigDict(extra="ignore")

    weekly_capacity_seconds: int
    weekly_capacity_hours: float
    working_days: dict[str, bool] = Field(default_factory=dict[str, bool])
    working_days_count: int
    daily_capacity_hours: float


class ForecastUserCapacityOut(BaseModel):
    """Returned by ``forecast_get_user_capacity``."""

    model_config = ConfigDict(extra="ignore")

    start_date: str | None = None
    end_date: str | None = None
    user: ForecastUserOut
    capacity_profile: ForecastUserCapacityProfile
    period_capacity_hours: float | None = None
