"""forecast.modules.clients.tools: register all tools on the FastMCP instance."""

from fastmcp import FastMCP

from forecast.modules.clients.tools.get_client_details import (
    register as _reg_get_client_details,
)
from forecast.modules.clients.tools.get_clients import register as _reg_get_clients


def register(mcp: FastMCP) -> None:
    """Register all tools on the given FastMCP instance."""
    _reg_get_client_details(mcp)
    _reg_get_clients(mcp)
