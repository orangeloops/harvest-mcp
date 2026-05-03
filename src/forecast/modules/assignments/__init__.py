"""forecast.modules.assignments: register all components on the FastMCP instance."""

from fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register assignments tools/resources/prompts."""
    from forecast.modules.assignments.tools import register as _reg_tools

    _reg_tools(mcp)
