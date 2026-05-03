"""harvest.modules.users.resources: register all resources on the FastMCP instance."""

from fastmcp import FastMCP

from harvest.modules.users.resources.me_resource import register as _reg_me_resource
from harvest.modules.users.resources.users_resource import (
    register as _reg_users_resource,
)


def register(mcp: FastMCP) -> None:
    """Register all resources on the given FastMCP instance."""
    _reg_me_resource(mcp)
    _reg_users_resource(mcp)
