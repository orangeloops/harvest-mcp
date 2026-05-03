"""Pydantic response models for the Forecast projects service.

OpenAPI ref: ``#/components/schemas/Project``.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, computed_field


class ForecastProject(BaseModel):
    """A Forecast project as returned by the API.

    Note: Forecast Projects only carry a ``client_id`` (no nested
    ``client`` object). To resolve client names you need to look up the
    client separately via the clients service.
    """

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    id: int
    name: str | None = None
    code: str | None = None
    client_id: int | None = None
    harvest_id: int | None = None
    start_date: str | None = None
    end_date: str | None = None
    archived: bool | None = None
    tags: list[str] = Field(default_factory=list[str])
    notes: str | None = None
    color: str | None = None
    updated_at: str | None = None
    updated_by_id: int | None = None


class ForecastProjectOut(BaseModel):
    """LLM-facing projection of ``ForecastProject`` (curated fields only)."""

    model_config = ConfigDict(extra="ignore")

    id: int
    name: str | None = None
    code: str | None = None
    client_id: int | None = None
    harvest_id: int | None = None
    start_date: str | None = None
    end_date: str | None = None
    archived: bool | None = None
    tags: list[str] = Field(default_factory=list[str])
    notes: str | None = None
    color: str | None = None

    @computed_field
    @property
    def is_active(self) -> bool | None:
        """True when the project is not archived; None if ``archived`` is unknown."""
        if self.archived is None:
            return None
        return not self.archived


class ForecastProjectsOut(BaseModel):
    """Wrapper for list-of-projects responses.

    Forecast does not paginate; ``total_entries`` and ``fetched_all_pages``
    are local augmentations to surface the row count to the LLM.
    """

    model_config = ConfigDict(extra="ignore")

    projects: list[ForecastProjectOut] = Field(default_factory=list[ForecastProjectOut])
    total_entries: int = 0
    fetched_all_pages: bool = True
