"""harvest.modules.projects.tools: register all tools on the FastMCP instance."""

from fastmcp import FastMCP

from harvest.modules.projects.tools.get_project_details import (
    register as _reg_get_project_details,
)
from harvest.modules.projects.tools.get_project_members import (
    register as _reg_get_project_members,
)
from harvest.modules.projects.tools.get_projects import register as _reg_get_projects


def register(mcp: FastMCP) -> None:
    """Register all tools on the given FastMCP instance."""
    _reg_get_project_details(mcp)
    _reg_get_project_members(mcp)
    _reg_get_projects(mcp)
