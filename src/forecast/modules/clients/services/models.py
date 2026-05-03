"""Pydantic response models for the Forecast clients service.

OpenAPI ref: ``#/components/schemas/Client``.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, computed_field


class ForecastClient(BaseModel):
    """A Forecast client as returned by the API."""

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    id: int
    name: str | None = None
    archived: bool | None = None
    harvest_id: int | None = None
    updated_at: str | None = None
    updated_by_id: int | None = None


class ForecastClientOut(BaseModel):
    """LLM-facing projection of ``ForecastClient`` (curated fields only).

    ``is_active`` is a derived field — Forecast itself only reports
    ``archived``; we negate it for an LLM-friendlier shape.
    """

    model_config = ConfigDict(extra="ignore")

    id: int
    name: str | None = None
    harvest_id: int | None = None
    archived: bool | None = None

    @computed_field
    @property
    def is_active(self) -> bool | None:
        """True when the client is not archived; None if ``archived`` is unknown."""
        if self.archived is None:
            return None
        return not self.archived


class ForecastClientsOut(BaseModel):
    """Wrapper for list-of-clients responses.

    Forecast does not paginate; ``total_entries`` and ``fetched_all_pages``
    are local augmentations to surface the row count to the LLM.
    """

    model_config = ConfigDict(extra="ignore")

    clients: list[ForecastClientOut] = Field(default_factory=list[ForecastClientOut])
    total_entries: int = 0
    fetched_all_pages: bool = True
