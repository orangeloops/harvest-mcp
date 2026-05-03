"""MCP app entrypoint that registers all providers.

Importing this module constructs the shared :obj:`~core.mcp_server.mcp`
instance and registers Harvest and Forecast tools in module scope.
"""

from core.mcp_server import mcp
from forecast import register_forecast
from harvest import register_harvest

register_harvest(mcp)
register_forecast(mcp)

__all__ = ["mcp"]
