"""forecast.modules.projects: register all components on the FastMCP instance."""

from fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register projects tools/resources/prompts."""
    from forecast.modules.projects.resources import register as _reg_resources
    from forecast.modules.projects.tools import register as _reg_tools

    _reg_tools(mcp)
    _reg_resources(mcp)
