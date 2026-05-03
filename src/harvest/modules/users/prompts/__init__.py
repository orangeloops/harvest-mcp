"""harvest.modules.users.prompts: register all prompts on the FastMCP instance."""

from fastmcp import FastMCP

from harvest.modules.users.prompts.weekly_summary_prompt import (
    register as _reg_weekly_summary_prompt,
)


def register(mcp: FastMCP) -> None:
    """Register all prompts on the given FastMCP instance."""
    _reg_weekly_summary_prompt(mcp)
