"""Forecast MCP Server — Main package.

Exposes ``register_forecast(mcp)`` which explicitly registers every
Forecast tool and resource on the given FastMCP instance.

The per-module ``register`` imports live INSIDE ``register_forecast`` to
keep the provider tree out of import side-effects (mirrors the structure
of ``harvest/__init__.py``).
"""

from __future__ import annotations

from fastmcp import FastMCP


def register_forecast(_mcp: FastMCP) -> None:
    """Register all public Forecast components on the MCP server.

    Args:
        _mcp: Target FastMCP instance (assignments, cache, clients, projects, users).
    """
    from forecast.cache import register as _reg_cache
    from forecast.modules.assignments import register as _reg_assignments
    from forecast.modules.clients import register as _reg_clients
    from forecast.modules.projects import register as _reg_projects
    from forecast.modules.users import register as _reg_users

    _reg_assignments(_mcp)
    _reg_cache(_mcp)
    _reg_clients(_mcp)
    _reg_projects(_mcp)
    _reg_users(_mcp)


__all__ = ["register_forecast"]
