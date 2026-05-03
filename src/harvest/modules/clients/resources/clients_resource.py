"""Clients resource - list of active clients."""

from fastmcp import FastMCP
from fastmcp.resources.base import ResourceResult

from core.helpers.models import as_resource, to_out_list
from harvest.modules.clients.services.clients_service import fetch_clients
from harvest.modules.clients.services.models import (
    HarvestClientOut,
    HarvestClientsOut,
)


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.resource("harvest://clients", name="harvest_clients")
    async def clients_resource() -> ResourceResult:
        """List of active clients from Harvest.

        This resource provides a cached list of all active clients.
        Data is cached and auto-refreshes every 5 minutes.
        """
        clients = await fetch_clients(is_active=True)
        return as_resource(
            HarvestClientsOut(
                clients=to_out_list(HarvestClientOut, clients),
                total_entries=len(clients),
            )
        )
