"""harvest.modules.time_entries.prompts: register all prompts on the FastMCP instance."""

from fastmcp import FastMCP

from harvest.modules.time_entries.prompts.log_time_prompt import (
    register as _reg_log_time_prompt,
)
from harvest.modules.time_entries.prompts.start_work_prompt import (
    register as _reg_start_work_prompt,
)


def register(mcp: FastMCP) -> None:
    """Register all prompts on the given FastMCP instance."""
    _reg_log_time_prompt(mcp)
    _reg_start_work_prompt(mcp)
