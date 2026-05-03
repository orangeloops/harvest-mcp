"""forecast.modules.users.tools: register all tools on the FastMCP instance."""

from fastmcp import FastMCP

from forecast.modules.users.tools.get_my_user_details import (
    register as _reg_get_my_user_details,
)
from forecast.modules.users.tools.get_user_capacity import (
    register as _reg_get_user_capacity,
)
from forecast.modules.users.tools.get_user_details import (
    register as _reg_get_user_details,
)
from forecast.modules.users.tools.get_users import register as _reg_get_users


def register(mcp: FastMCP) -> None:
    """Register all tools on the given FastMCP instance."""
    _reg_get_my_user_details(mcp)
    _reg_get_user_capacity(mcp)
    _reg_get_user_details(mcp)
    _reg_get_users(mcp)
