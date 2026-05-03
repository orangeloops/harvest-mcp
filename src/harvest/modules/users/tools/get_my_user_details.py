"""Get user details from Harvest."""

from fastmcp import FastMCP
from mcp.types import ToolAnnotations

from core.helpers.models import to_out
from harvest.modules.users.services.models import HarvestUserOut
from harvest.modules.users.services.users_service import fetch_my_user


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_get_my_user_details",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"harvest", "users"},
        timeout=30.0,
    )
    async def get_my_user_details() -> HarvestUserOut:
        """Retrieve details for the authenticated user."""
        return to_out(HarvestUserOut, await fetch_my_user())
