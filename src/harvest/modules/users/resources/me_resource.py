"""Current authenticated user resource."""

from fastmcp import FastMCP
from fastmcp.resources.base import ResourceResult

from core.helpers.models import as_resource, to_out
from harvest.modules.users.services.models import HarvestUserOut
from harvest.modules.users.services.users_service import fetch_my_user


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.resource("harvest://me", name="harvest_me")
    async def me_resource() -> ResourceResult:
        """Current authenticated user details."""
        return as_resource(to_out(HarvestUserOut, await fetch_my_user()))
