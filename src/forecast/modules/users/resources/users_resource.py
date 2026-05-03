"""Users resource - list of active users (Forecast)."""

from fastmcp import FastMCP
from fastmcp.resources.base import ResourceResult

from core.helpers.models import as_resource, to_out_list
from forecast.modules.users.services.models import ForecastUserOut, ForecastUsersOut
from forecast.modules.users.services.users_service import fetch_users


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.resource("forecast://users", name="forecast_users")
    async def users_resource() -> ResourceResult:
        """List of active users from Forecast."""
        users = await fetch_users(is_active=True)
        return as_resource(
            ForecastUsersOut(
                users=to_out_list(ForecastUserOut, users),
                total_entries=len(users),
            )
        )
