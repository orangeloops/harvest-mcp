"""Get client details from Forecast."""

from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import to_out
from forecast.modules.clients.handlers.resolve_client import resolve_client
from forecast.modules.clients.services.models import ForecastClientOut


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="forecast_get_client_details",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"forecast", "clients"},
        timeout=30.0,
    )
    async def get_client_details(
        client_id: Annotated[
            int | None,
            Field(description="Forecast client ID.", ge=1),
        ] = None,
        client_name: Annotated[
            str | None,
            Field(description="Client name (partial match, case-insensitive)."),
        ] = None,
    ) -> ForecastClientOut:
        """Get detailed information about a specific client by name or ID.

        Raises:
            ToolError: If name lookup returns no matches or multiple
                ambiguous matches.
        """
        client = await resolve_client(client_id, client_name)
        return to_out(ForecastClientOut, client)
