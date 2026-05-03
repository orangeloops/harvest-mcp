"""harvest.modules.tasks: register all components on the FastMCP instance."""

from fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register tasks tools/resources/prompts."""
    from harvest.modules.tasks.tools import register as _reg_tools

    _reg_tools(mcp)
