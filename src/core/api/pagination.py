"""Generic pagination helper for API requests.

Eliminates duplicated fetch-all-pages logic between Harvest and Forecast.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Coroutine
from typing import Any

logger = logging.getLogger(__name__)

DEFAULT_MAX_PAGES = 50


async def fetch_all_pages(
    request_fn: Callable[..., Coroutine[Any, Any, dict[str, Any]]],
    path: str,
    collection_key: str,
    params: dict[str, Any] | None = None,
    *,
    max_pages: int = DEFAULT_MAX_PAGES,
) -> dict[str, Any]:
    """Fetch pages from a paginated API endpoint, capped at ``max_pages``.

    Args:
        request_fn: Async function that makes a single API request
            (e.g. harvest_request, forecast_request).
        path: The API endpoint path.
        collection_key: The key in the response containing the items.
        params: Base query parameters.
        max_pages: Hard upper bound on the number of pages fetched. When
            the upstream reports more pages than this, the loop stops
            early and the result carries ``fetched_all_pages=False`` plus
            ``truncated_to_pages=max_pages`` so callers can surface the
            partial result.

    Returns:
        Dictionary with the collected items, ``total_entries`` (count of
        items returned), ``fetched_all_pages`` (True only when every
        upstream page was consumed), and ``truncated_to_pages`` (the cap
        value when truncation kicked in, otherwise ``None``).
    """
    if params is None:
        params = {}

    page_params = dict(params)
    page_params["per_page"] = "2000"
    page_params["page"] = "1"

    all_items: list[Any] = []
    total_pages = 1
    current_page = 1
    pages_fetched = 0

    while current_page <= total_pages and pages_fetched < max_pages:
        page_params["page"] = str(current_page)
        response = await request_fn(path, page_params)

        if collection_key in response:
            all_items.extend(response[collection_key])

        total_pages = response.get("total_pages", 1)
        current_page += 1
        pages_fetched += 1

    truncated = pages_fetched < total_pages
    if truncated:
        logger.warning(
            "Paginated fetch for %s capped at %d/%d pages",
            path,
            pages_fetched,
            total_pages,
        )

    return {
        collection_key: all_items,
        "total_entries": len(all_items),
        "fetched_all_pages": not truncated,
        "truncated_to_pages": max_pages if truncated else None,
    }
