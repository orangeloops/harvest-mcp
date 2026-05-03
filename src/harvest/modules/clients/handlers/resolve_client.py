"""Client identity resolution.

Composes the by-id and by-name lookups exposed by ``clients_service``
into a single entry point that tools can call regardless of which
input the user supplied.

Tools call :func:`resolve_client` and use the returned model directly,
including its ``id`` when a downstream API call only needs the integer.
"""

from __future__ import annotations

from fastmcp.exceptions import ToolError

from harvest.modules.clients.services.clients_service import (
    find_client_by_id,
    find_client_by_name,
)
from harvest.modules.clients.services.models import HarvestClient


async def resolve_client(
    client_id: int | None,
    client_name: str | None,
) -> HarvestClient:
    """Return the client matching ``client_id`` or ``client_name``.

    Args:
        client_id: Numeric Harvest client id (preferred).
        client_name: Client name fragment (case-insensitive substring).
            Resolved via the shared ``resolve_by_name`` helper.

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
