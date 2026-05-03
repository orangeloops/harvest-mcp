"""Clients resource - list of active clients (Forecast)."""

from fastmcp import FastMCP
from fastmcp.resources.base import ResourceResult

from core.helpers.models import as_resource, to_out_list
from forecast.modules.clients.services.clients_service import fetch_clients
from forecast.modules.clients.services.models import (
    ForecastClientOut,
    ForecastClientsOut,
)


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.resource("forecast://clients", name="forecast_clients")
    async def clients_resource() -> ResourceResult:
        """List of active clients from Forecast."""
        clients = await fetch_clients(is_active=True)
        return as_resource(
            ForecastClientsOut(
                clients=to_out_list(ForecastClientOut, clients),
                total_entries=len(clients),
            )
        )
