"""List users from Forecast."""

from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import to_out_list
from forecast.modules.users.services.models import (
    ForecastUserOut,
    ForecastUsersOut,
)
from forecast.modules.users.services.users_service import fetch_users


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="forecast_get_users",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"forecast", "users"},
        timeout=30.0,
    )
    async def get_users(
        is_active: Annotated[
            bool | None,
            Field(
                description=(
                    "Pass true to only return active users and false to "
                    "return inactive users."
                )
            ),
        ] = None,
    ) -> ForecastUsersOut:
        """List all users in your Forecast account."""
        users = await fetch_users(is_active=is_active)
        return ForecastUsersOut(
            users=to_out_list(ForecastUserOut, users),
            total_entries=len(users),
        )
