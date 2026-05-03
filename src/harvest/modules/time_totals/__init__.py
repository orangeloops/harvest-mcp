"""harvest.modules.time_totals: register all components on the FastMCP instance."""

from fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register time total tools."""
    from harvest.modules.time_totals.tools import register as _reg_tools

    _reg_tools(mcp)
