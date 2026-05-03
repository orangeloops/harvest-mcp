"""User identity resolution for Forecast user tools."""

from __future__ import annotations

from fastmcp.exceptions import ToolError

from forecast.modules.users.services.models import ForecastUser
from forecast.modules.users.services.users_service import (
    find_user_by_id,
    find_user_by_name,
)


async def resolve_user(
    user_id: int | None,
    user_name: str | None,
) -> ForecastUser:
    """Return the user matching ``user_id`` or ``user_name``.

    Raises:
        ToolError: When neither argument is provided, when both are
            provided, when no match is found, or when the name resolves
            to multiple users.
    """
    if user_id is not None and user_name is not None:
        raise ToolError("Provide either user_id or user_name, not both.")
    if user_id is None and user_name is None:
        raise ToolError("Either user_id or user_name is required.")

    if user_name is not None:
        return await find_user_by_name(user_name)

    assert user_id is not None  # narrowing for pyright
    return await find_user_by_id(user_id)
