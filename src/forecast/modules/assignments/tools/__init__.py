"""forecast.modules.assignments.tools: register all tools on the FastMCP instance."""

from fastmcp import FastMCP

from forecast.modules.assignments.tools.get_project_assignments import (
    register as _reg_get_project_assignments,
)
from forecast.modules.assignments.tools.get_user_assignments import (
    register as _reg_get_user_assignments,
)


def register(mcp: FastMCP) -> None:
    """Register all tools on the given FastMCP instance."""
    _reg_get_project_assignments(mcp)
    _reg_get_user_assignments(mcp)
