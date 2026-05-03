"""harvest.modules.time_entries: register all components on the FastMCP instance."""

from fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register time_entries tools/resources/prompts."""
    from harvest.modules.time_entries.prompts import register as _reg_prompts
    from harvest.modules.time_entries.tools import register as _reg_tools

    _reg_tools(mcp)
    _reg_prompts(mcp)
