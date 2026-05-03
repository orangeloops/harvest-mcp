"""Get user details from Forecast."""

from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import to_out
from forecast.modules.users.handlers.resolve_user import resolve_user
from forecast.modules.users.services.models import ForecastUserOut


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="forecast_get_user_details",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"forecast", "users"},
        timeout=30.0,
    )
    async def get_user_details(
        user_id: Annotated[
            int | None,
            Field(description="Forecast user ID.", ge=1),
        ] = None,
        user_name: Annotated[
            str | None,
            Field(description="User name (partial match, case-insensitive)."),
        ] = None,
    ) -> ForecastUserOut:
        """Retrieve details for a specific user by name or ID.

        Raises:
            ToolError: If name lookup returns no matches or multiple
                ambiguous matches.
        """
        user = await resolve_user(user_id, user_name)
        return to_out(ForecastUserOut, user)
