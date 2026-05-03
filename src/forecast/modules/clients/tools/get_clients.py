"""List clients from Forecast."""

from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import to_out_list
from forecast.modules.clients.services.clients_service import fetch_clients
from forecast.modules.clients.services.models import (
    ForecastClientOut,
    ForecastClientsOut,
)


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="forecast_get_clients",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"forecast", "clients"},
        timeout=30.0,
    )
    async def get_clients(
        is_active: Annotated[
            bool | None,
            Field(
                description=(
                    "Pass true to only return active clients and false to "
                    "return inactive clients."
                )
            ),
        ] = None,
    ) -> ForecastClientsOut:
        """List clients with optional filtering."""
        clients = await fetch_clients(is_active=is_active)
        return ForecastClientsOut(
            clients=to_out_list(ForecastClientOut, clients),
            total_entries=len(clients),
        )
