"""harvest.modules.tasks.tools: register all tools on the FastMCP instance."""

from fastmcp import FastMCP

from harvest.modules.tasks.tools.get_project_tasks import (
    register as _reg_get_project_tasks,
)
from harvest.modules.tasks.tools.get_tasks import register as _reg_get_tasks


def register(mcp: FastMCP) -> None:
    """Register all tools on the given FastMCP instance."""
    _reg_get_project_tasks(mcp)
    _reg_get_tasks(mcp)
