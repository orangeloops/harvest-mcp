"""forecast.modules.projects.resources: register all resources on the FastMCP instance."""

from fastmcp import FastMCP

from forecast.modules.projects.resources.projects_resource import (
    register as _reg_projects_resource,
)


def register(mcp: FastMCP) -> None:
    """Register all resources on the given FastMCP instance."""
    _reg_projects_resource(mcp)
