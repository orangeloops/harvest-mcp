"""Helpers for Harvest time totals reports."""

from datetime import date, timedelta
from typing import Any

from core.api.pagination import fetch_all_pages
from core.helpers.date import parse_iso_date
from harvest.api import harvest_request
from harvest.modules.time_totals.cache.time_totals_cache import (
    get_cached_time_totals,
    set_cached_time_totals,
)

# Harvest caps report windows; longer spans are fetched in chunks and merged.
MAX_RANGE_DAYS = 365
# Fields summed when merging chunked time-report rows.
NUMERIC_FIELDS = ("total_hours", "billable_hours", "billable_amount")


def _build_params(
    start_date: str,
    end_date: str,
    include_fixed_fee: bool | None,
    extra_params: dict[str, Any] | None,
) -> dict[str, Any]:
    """Build query params for a Harvest time report request."""
    params = {"from": start_date, "to": end_date}
    if include_fixed_fee is not None:
        params["include_fixed_fee"] = "true" if include_fixed_fee else "false"
    if extra_params:
        params.update(extra_params)
    return params


def _split_date_ranges(start_date: date, end_date: date) -> list[tuple[date, date]]:
    """Split ``[start_date, end_date]`` into chunks of at most ``MAX_RANGE_DAYS``."""
    ranges = []
    current = start_date
    while current <= end_date:
        chunk_end = min(current + timedelta(days=MAX_RANGE_DAYS - 1), end_date)
        ranges.append((current, chunk_end))
        current = chunk_end + timedelta(days=1)
    return ranges


def _merge_results(
    report_type: str, results: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Sum numeric totals across chunked API responses keyed by entity and currency."""
    if report_type == "clients":
        id_field = "client_id"
    elif report_type == "projects":
        id_field = "project_id"
    elif report_type == "tasks":
        id_field = "task_id"
    else:
        id_field = "user_id"

    # Merge chunked results by entity + currency to avoid double-counting.
    merged: dict[tuple[int | None, str | None], dict[str, Any]] = {}
    for item in results:
        key = (item.get(id_field), item.get("currency"))
        if key not in merged:
            merged[key] = dict(item)
            for field in NUMERIC_FIELDS:
                if field in merged[key] and merged[key][field] is None:
                    merged[key][field] = 0
            continue

        target = merged[key]
        for field in NUMERIC_FIELDS:
            if field in item:
                base_value = target.get(field) or 0
                add_value = item.get(field) or 0
                target[field] = float(base_value) + float(add_value)

    return list(merged.values())


async def _fetch_single_range(
    report_type: str,
    start_date: str,
    end_date: str,
    include_fixed_fee: bool | None,
    fetch_all: bool,
    extra_params: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Fetch one contiguous date range, using cache when ``fetch_all`` is true."""
    params = _build_params(start_date, end_date, include_fixed_fee, extra_params)

    if fetch_all:
        cached = await get_cached_time_totals(
            report_type=report_type,
            start_date=start_date,
            end_date=end_date,
            include_fixed_fee=include_fixed_fee,
            extra_params=extra_params,
        )
        if cached is not None:
            return cached

        response = await fetch_all_pages(
            harvest_request, f"reports/time/{report_type}", "results", params
        )
        await set_cached_time_totals(
            report_type=report_type,
            start_date=start_date,
            end_date=end_date,
            include_fixed_fee=include_fixed_fee,
            extra_params=extra_params,
            data=response,
        )
        return response

    return await harvest_request(f"reports/time/{report_type}", params)


async def fetch_time_totals(
    report_type: str,
    start_date: str,
    end_date: str,
    include_fixed_fee: bool | None,
    fetch_all: bool,
    extra_params: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Fetch time totals for ``report_type`` with optional cache and long-range chunking.

    Args:
        report_type: Harvest report segment (e.g. ``clients``, ``projects``, ``tasks``).
        start_date: Inclusive ISO date (YYYY-MM-DD).
        end_date: Inclusive ISO date (YYYY-MM-DD).
        include_fixed_fee: Whether to include fixed-fee amounts when supported.
        fetch_all: When true, paginate through all pages and optionally use TTL cache.
        extra_params: Additional query parameters forwarded to the report endpoint.

    Returns:
        API-shaped dict with a ``results`` list (and pagination metadata when
        a single-range fetch was used without manual merge).
    """

    start_date_obj = parse_iso_date(start_date)
    end_date_obj = parse_iso_date(end_date)

    if start_date_obj > end_date_obj:
        return await _fetch_single_range(
            report_type,
            start_date_obj.isoformat(),
            end_date_obj.isoformat(),
            include_fixed_fee,
            fetch_all,
            extra_params,
        )

    total_days = (end_date_obj - start_date_obj).days + 1
    if total_days <= MAX_RANGE_DAYS:
        return await _fetch_single_range(
            report_type,
            start_date_obj.isoformat(),
            end_date_obj.isoformat(),
            include_fixed_fee,
            fetch_all,
            extra_params,
        )

    ranges = _split_date_ranges(start_date_obj, end_date_obj)
    combined_results: list[dict[str, Any]] = []
    for chunk_start_obj, chunk_end_obj in ranges:
        chunk_response = await _fetch_single_range(
            report_type,
            chunk_start_obj.isoformat(),
            chunk_end_obj.isoformat(),
            include_fixed_fee,
            True,
            extra_params,
        )
        combined_results.extend(chunk_response.get("results", []))

    merged_results = _merge_results(report_type, combined_results)
    return {
        "results": merged_results,
        "total_entries": len(merged_results),
        "fetched_all_pages": True,
    }
