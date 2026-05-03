"""List clients from Harvest."""

from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import to_out_list
from harvest.modules.clients.services.clients_service import fetch_clients
from harvest.modules.clients.services.models import (
    HarvestClientOut,
    HarvestClientsOut,
)


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_get_clients",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"harvest", "clients"},
        timeout=30.0,
    )
    async def get_clients(
        is_active: Annotated[
            bool | None,
            Field(
                description=(
                    "Pass true to return only active clients, false for "
                    "inactive only. Omit to return all."
                )
            ),
        ] = None,
    ) -> HarvestClientsOut:
        """List clients with optional filtering."""
        clients = await fetch_clients(is_active=is_active)
        return HarvestClientsOut(
            clients=to_out_list(HarvestClientOut, clients),
            total_entries=len(clients),
        )
