"""Pydantic response models for the harvest cache tools."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class HarvestRefreshCacheConfirmation(BaseModel):
    """Returned by ``harvest_refresh_cache`` when no ``cache_type`` was given.

    Acts as an explicit confirmation prompt back to the LLM so it knows
    to re-issue the call with ``cache_type='all'``.
    """

    model_config = ConfigDict(extra="ignore")

    warning: str
    message: str
    confirmation_required: bool = True
    suggested_cache_type: str = "all"
    valid_cache_types: list[str] = Field(default_factory=list[str])


class HarvestRefreshCacheResult(BaseModel):
    """Successful refresh result returned by ``harvest_refresh_cache``."""

    model_config = ConfigDict(extra="ignore")

    cleared: list[str] = Field(default_factory=list[str])
    status: str = "ok"
