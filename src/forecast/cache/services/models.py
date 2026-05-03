"""Pydantic response models for the forecast cache tools."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class ForecastRefreshCacheConfirmation(BaseModel):
    """Returned by ``forecast_refresh_cache`` when no ``cache_type`` was given."""

    model_config = ConfigDict(extra="ignore")

    warning: str
    message: str
    confirmation_required: bool = True
    suggested_cache_type: str = "all"
    valid_cache_types: list[str] = Field(default_factory=list[str])


class ForecastRefreshCacheResult(BaseModel):
    """Successful refresh result returned by ``forecast_refresh_cache``."""

    model_config = ConfigDict(extra="ignore")

    cleared: list[str] = Field(default_factory=list[str])
    status: str = "ok"
