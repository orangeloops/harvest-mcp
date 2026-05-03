"""forecast.modules.users: register all components on the FastMCP instance."""

from fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register users tools/resources/prompts."""
    from forecast.modules.users.resources import register as _reg_resources
    from forecast.modules.users.tools import register as _reg_tools

    _reg_tools(mcp)
    _reg_resources(mcp)
