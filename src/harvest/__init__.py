"""Harvest MCP Server — Main package.

Exposes ``register_harvest(mcp)`` which explicitly registers every Harvest
tool, resource, and prompt on the given FastMCP instance.

The per-module ``register`` imports live INSIDE ``register_harvest`` to
avoid triggering provider-tree imports just because someone imported
``harvest.config``.
"""

from __future__ import annotations

from fastmcp import FastMCP


def register_harvest(_mcp: FastMCP) -> None:
    """Register all public Harvest components on the MCP server."""
    from harvest.cache import register as _reg_cache
    from harvest.modules.clients import register as _reg_clients
    from harvest.modules.projects import register as _reg_projects
    from harvest.modules.tasks import register as _reg_tasks
    from harvest.modules.time_entries import register as _reg_time_entries
    from harvest.modules.time_totals import register as _reg_time_totals
    from harvest.modules.users import register as _reg_users

    _reg_cache(_mcp)
    _reg_clients(_mcp)
    _reg_projects(_mcp)
    _reg_tasks(_mcp)
    _reg_time_entries(_mcp)
    _reg_time_totals(_mcp)
    _reg_users(_mcp)


__all__ = ["register_harvest"]
