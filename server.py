#!/usr/bin/env python3
"""Local stdio entry point for the Harvest/Forecast MCP server."""

import logging

from core.app import mcp
from core.config import core_settings

logging.basicConfig(level=getattr(logging, core_settings.log_level))


def main() -> None:
    """Run the MCP server over stdio."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
