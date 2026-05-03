"""Basic Harvest validation coverage."""

import pytest
from fastmcp.exceptions import ToolError

from core.app import mcp


@pytest.mark.unit
async def test_multi_filter_requires_at_least_one_filter() -> None:
    """Invalid input fails before any Harvest API request is attempted."""
    with pytest.raises(ToolError, match="At least one client, project, or user"):
        await mcp.call_tool("harvest_get_time_total_multi_filter", {})
