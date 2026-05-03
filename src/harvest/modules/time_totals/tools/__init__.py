"""harvest.modules.time_totals.tools: register all tools on the FastMCP instance."""

from fastmcp import FastMCP

from harvest.modules.time_totals.tools.get_planned_vs_tracked import (
    register as _reg_get_planned_vs_tracked,
)
from harvest.modules.time_totals.tools.get_time_total_by_client import (
    register as _reg_get_time_total_by_client,
)
from harvest.modules.time_totals.tools.get_time_total_by_project import (
    register as _reg_get_time_total_by_project,
)
from harvest.modules.time_totals.tools.get_time_total_by_tasks import (
    register as _reg_get_time_total_by_tasks,
)
from harvest.modules.time_totals.tools.get_time_total_by_user import (
    register as _reg_get_time_total_by_user,
)
from harvest.modules.time_totals.tools.get_time_total_multi_filter import (
    register as _reg_get_time_total_multi_filter,
)


def register(mcp: FastMCP) -> None:
    """Register all tools on the given FastMCP instance."""
    _reg_get_planned_vs_tracked(mcp)
    _reg_get_time_total_by_client(mcp)
    _reg_get_time_total_by_project(mcp)
    _reg_get_time_total_by_tasks(mcp)
    _reg_get_time_total_by_user(mcp)
    _reg_get_time_total_multi_filter(mcp)
