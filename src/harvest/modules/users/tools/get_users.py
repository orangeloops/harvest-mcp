"""List users from Harvest."""

from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import to_out_list
from harvest.modules.users.services.models import HarvestUserOut, HarvestUsersOut
from harvest.modules.users.services.users_service import fetch_users


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_get_users",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"harvest", "users"},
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
    ) -> HarvestUsersOut:
        """List all users in your Harvest account."""
        if is_active is None:
            is_active = True

        users = await fetch_users(is_active=is_active)
        return HarvestUsersOut(
            users=to_out_list(HarvestUserOut, users),
            total_entries=len(users),
        )
