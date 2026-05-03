"""Get authenticated user details from Forecast."""

from fastmcp import FastMCP
from mcp.types import ToolAnnotations

from core.helpers.models import to_out
from forecast.modules.users.services.models import ForecastUserOut
from forecast.modules.users.services.users_service import fetch_my_user


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="forecast_get_my_user_details",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"forecast", "users"},
        timeout=30.0,
    )
    async def get_my_user_details() -> ForecastUserOut:
        """Retrieve details for the authenticated user."""
        return to_out(ForecastUserOut, await fetch_my_user())
