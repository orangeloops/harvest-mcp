"""forecast.modules.clients.resources: register all resources on the FastMCP instance."""

from fastmcp import FastMCP

from forecast.modules.clients.resources.clients_resource import (
    register as _reg_clients_resource,
)


def register(mcp: FastMCP) -> None:
    """Register all resources on the given FastMCP instance."""
    _reg_clients_resource(mcp)
