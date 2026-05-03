"""Refresh cache tool."""

from typing import Annotated

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from core.cache.cache_manager import clear_cache_by_prefix
from harvest.cache.provider import PROVIDER_ID
from harvest.cache.services.models import (
    HarvestRefreshCacheConfirmation,
    HarvestRefreshCacheResult,
)

# Individual TTL-cache buckets under the Harvest provider prefix.
ALL_CACHE_TYPES = [
    "clients",
    "projects",
    "tasks",
    "time_entries",
    "time_totals",
    "users",
]


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_refresh_cache",
        annotations=ToolAnnotations(
            readOnlyHint=False,
            destructiveHint=True,
            idempotentHint=True,
            openWorldHint=False,
        ),
        tags={"harvest", "cache"},
        timeout=30.0,
    )
    async def refresh_cache(
        cache_type: Annotated[
            str | None,
            Field(
                description=(
                    "Cache bucket to clear. One of 'users', 'clients', "
                    "'projects', 'tasks', 'time_entries', 'time_totals', "
                    "or 'all' (explicit confirmation). Omit to receive a "
                    "confirmation prompt."
                )
            ),
        ] = None,
    ) -> HarvestRefreshCacheConfirmation | HarvestRefreshCacheResult:
        """Clear cached Harvest data for the current user.

        Removes the current user's cached data so the next request will
        fetch fresh data from the Harvest API.
        """
        valid_types = [*ALL_CACHE_TYPES, "all"]

        if cache_type is None:
            return HarvestRefreshCacheConfirmation(
                warning="Confirmation required to refresh all caches.",
                message="Re-run with cache_type='all' to refresh everything.",
                valid_cache_types=valid_types,
            )

        if cache_type not in valid_types:
            raise ToolError(f"Invalid cache_type. Must be one of: {valid_types}")

        targets = ALL_CACHE_TYPES if cache_type == "all" else [cache_type]
        cleared = []

        for target in targets:
            await clear_cache_by_prefix(PROVIDER_ID, target)
            cleared.append(target)

        return HarvestRefreshCacheResult(cleared=cleared)
