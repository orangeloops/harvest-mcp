"""Users resource - list of active users."""

from fastmcp import FastMCP
from fastmcp.resources.base import ResourceResult

from core.helpers.models import as_resource, to_out_list
from harvest.modules.users.services.models import HarvestUserOut, HarvestUsersOut
from harvest.modules.users.services.users_service import fetch_users


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.resource("harvest://users", name="harvest_users")
    async def users_resource() -> ResourceResult:
        """List of active users from Harvest.

        This resource provides a cached list of all active users.
        Data is cached and auto-refreshes every 5 minutes.
        """
        users = await fetch_users(is_active=True)
        return as_resource(
            HarvestUsersOut(
                users=to_out_list(HarvestUserOut, users),
                total_entries=len(users),
            )
        )
