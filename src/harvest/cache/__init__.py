"""harvest.cache: register all components on the FastMCP instance."""

from fastmcp import FastMCP

from harvest.cache.tools import register as _reg_tools


def register(mcp: FastMCP) -> None:
    """Register cache tools/resources/prompts."""
    _reg_tools(mcp)
