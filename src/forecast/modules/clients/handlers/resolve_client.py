"""Client identity resolution for Forecast client tools."""

from __future__ import annotations

from fastmcp.exceptions import ToolError

from forecast.modules.clients.services.clients_service import (
    find_client_by_id,
    find_client_by_name,
)
from forecast.modules.clients.services.models import ForecastClient


async def resolve_client(
    client_id: int | None,
    client_name: str | None,
) -> ForecastClient:
    """Return the client matching ``client_id`` or ``client_name``.

    Raises:
        ToolError: When neither argument is provided, when both are
            provided, when no match is found, or when the name resolves
            to multiple clients.
    """
    if client_id is not None and client_name is not None:
        raise ToolError("Provide either client_id or client_name, not both.")
    if client_id is None and client_name is None:
        raise ToolError("Either client_id or client_name is required.")

    if client_name is not None:
        return await find_client_by_name(client_name)

    assert client_id is not None  # narrowing for pyright
    return await find_client_by_id(client_id)
