"""Unit tests for Forecast-side validation (tools, no live API)."""

import pytest
from fastmcp.exceptions import ToolError

from core.app import mcp


@pytest.mark.unit
async def test_user_capacity_requires_one_user_selector() -> None:
    """Mutually exclusive selector validation stays local and deterministic."""
    with pytest.raises(ToolError, match="Provide either user_id or user_name"):
        await mcp.call_tool(
            "forecast_get_user_capacity",
            {"user_id": 1, "user_name": "Ada"},
        )
