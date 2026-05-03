"""harvest.modules.time_entries.tools: register all tools on the FastMCP instance."""

from fastmcp import FastMCP

from harvest.modules.time_entries.tools.create_time_entry import (
    register as _reg_create_time_entry,
)
from harvest.modules.time_entries.tools.get_time_entries import (
    register as _reg_get_time_entries,
)
from harvest.modules.time_entries.tools.get_unsubmitted_timesheets import (
    register as _reg_get_unsubmitted_timesheets,
)
from harvest.modules.time_entries.tools.start_timer import register as _reg_start_timer
from harvest.modules.time_entries.tools.stop_timer import register as _reg_stop_timer


def register(mcp: FastMCP) -> None:
    """Register all tools on the given FastMCP instance."""
    _reg_create_time_entry(mcp)
    _reg_get_time_entries(mcp)
    _reg_get_unsubmitted_timesheets(mcp)
    _reg_start_timer(mcp)
    _reg_stop_timer(mcp)
