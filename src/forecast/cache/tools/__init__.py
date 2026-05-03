"""forecast.cache.tools: register all tools on the FastMCP instance."""

from fastmcp import FastMCP

from forecast.cache.tools.refresh_cache import register as _reg_refresh_cache


def register(mcp: FastMCP) -> None:
    """Register all tools on the given FastMCP instance."""
    _reg_refresh_cache(mcp)
