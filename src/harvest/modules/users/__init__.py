"""harvest.modules.users: register all components on the FastMCP instance."""

from fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register users tools/resources/prompts."""
    from harvest.modules.users.prompts import register as _reg_prompts
    from harvest.modules.users.resources import register as _reg_resources
    from harvest.modules.users.tools import register as _reg_tools

    _reg_tools(mcp)
    _reg_resources(mcp)
    _reg_prompts(mcp)
