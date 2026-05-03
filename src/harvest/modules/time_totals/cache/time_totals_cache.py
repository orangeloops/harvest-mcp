"""Cache helpers for time totals reports."""

from typing import Any, cast

from core.cache.cache_manager import (
    DEFAULT_TTL,
    clear_cache_by_prefix,
    get_cache,
    set_cache_with_ttl,
)
from harvest.cache.provider import PROVIDER_ID

_PREFIX = "time_totals:"


def _make_key(
    report_type: str,
    start_date: str,
    end_date: str,
    include_fixed_fee: bool | None,
    extra_params: dict[str, Any] | None = None,
) -> str:
    """Build a deterministic cache key for a time-totals report request."""
    include_flag = "none"
    if include_fixed_fee is True:
        include_flag = "true"
    elif include_fixed_fee is False:
        include_flag = "false"

    key = f"{report_type}|{start_date}|{end_date}|{include_flag}"
    if extra_params:
        extra_parts = "|".join(f"{k}={v}" for k, v in sorted(extra_params.items()))
        key = f"{key}|{extra_parts}"
    return f"{_PREFIX}{key}"


async def get_cached_time_totals(
    report_type: str,
    start_date: str,
    end_date: str,
    include_fixed_fee: bool | None,
    extra_params: dict[str, Any] | None = None,
) -> dict[str, Any] | None:
    """Return cached time totals when present."""
    cache_key = _make_key(
        report_type, start_date, end_date, include_fixed_fee, extra_params
    )
    return cast("dict[str, Any] | None", await get_cache(PROVIDER_ID, cache_key))


async def set_cached_time_totals(
    report_type: str,
    start_date: str,
    end_date: str,
    include_fixed_fee: bool | None,
    extra_params: dict[str, object] | None,
    data: dict[str, Any],
) -> None:
    """Store a time totals response."""
    cache_key = _make_key(
        report_type, start_date, end_date, include_fixed_fee, extra_params
    )
    await set_cache_with_ttl(PROVIDER_ID, cache_key, data, DEFAULT_TTL)


async def clear_time_totals_cache() -> None:
    """Clear all cached time totals responses."""
    await clear_cache_by_prefix(PROVIDER_ID, _PREFIX)
