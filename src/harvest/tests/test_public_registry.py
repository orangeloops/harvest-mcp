"""Smoke coverage for the public MCP surface."""

import pytest

from core.app import mcp


@pytest.mark.unit
async def test_public_mcp_surface_registers_expected_tools_and_samples() -> None:
    """Keep the public surface aligned with the blog-post edition."""
    tools = {tool.name for tool in await mcp.list_tools()}
    prompts = {prompt.name for prompt in await mcp.list_prompts()}
    resources = {str(resource.uri) for resource in await mcp.list_resources()}

    expected_tools = {
        "harvest_get_clients",
        "harvest_get_projects",
        "harvest_get_time_entries",
        "harvest_get_users",
        "harvest_get_planned_vs_tracked",
        "forecast_get_project_assignments",
        "forecast_get_user_assignments",
        "forecast_get_clients",
        "forecast_get_projects",
        "forecast_get_users",
        "forecast_get_user_capacity",
    }
    removed_tools = {
        "harvest_revoke_token",
        "harvest_get_company",
        "harvest_get_client_invoices",
        "harvest_get_project_budget_report",
        "harvest_get_user_billable_rates",
        "forecast_get_placeholders",
        "forecast_get_roles",
        "forecast_get_user_time_off",
    }

    assert expected_tools <= tools
    assert tools.isdisjoint(removed_tools)
    assert "harvest://company" not in resources
    assert {
        "harvest_log_time_prompt",
        "harvest_start_work_prompt",
        "harvest_weekly_summary_prompt",
    } <= prompts
    assert {
        "harvest://clients",
        "harvest://projects",
        "harvest://users",
        "harvest://me",
    } <= resources
