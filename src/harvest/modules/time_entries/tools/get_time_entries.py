"""List time entries from Harvest."""

from datetime import date
from typing import Annotated

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import parse_list, to_out_list
from harvest.modules.clients.handlers.resolve_client import resolve_client
from harvest.modules.projects.handlers.resolve_project import resolve_project
from harvest.modules.time_entries.services.models import (
    HarvestTimeEntriesOut,
    HarvestTimeEntry,
    HarvestTimeEntryOut,
)
from harvest.modules.time_entries.services.time_entries_service import (
    fetch_time_entries_response,
)
from harvest.modules.users.handlers.resolve_user import resolve_user


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="harvest_get_time_entries",
        annotations=ToolAnnotations(
            readOnlyHint=True,
            destructiveHint=True,
            idempotentHint=True,
            openWorldHint=True,
        ),
        tags={"harvest", "time_entries"},
        timeout=30.0,
    )
    async def get_time_entries(
        start_date: Annotated[
            str | None,
            Field(
                description="Start date filter (YYYY-MM-DD). Defaults to today.",
                pattern=r"^\d{4}-\d{2}-\d{2}$",
            ),
        ] = None,
        end_date: Annotated[
            str | None,
            Field(
                description="End date filter (YYYY-MM-DD). Defaults to today.",
                pattern=r"^\d{4}-\d{2}-\d{2}$",
            ),
        ] = None,
        user_id: Annotated[
            int | None,
            Field(description="Filter by user ID.", ge=1),
        ] = None,
        user_name: Annotated[
            str | None,
            Field(
                description=(
                    "Filter by user name (partial match, case-insensitive). "
                    "Resolves to user_id."
                )
            ),
        ] = None,
        client_id: Annotated[
            int | None,
            Field(description="Filter by client ID.", ge=1),
        ] = None,
        client_name: Annotated[
            str | None,
            Field(
                description=(
                    "Filter by client name (partial match, case-insensitive). "
                    "Resolves to client_id."
                )
            ),
        ] = None,
        project_id: Annotated[
            int | None,
            Field(description="Filter by project ID.", ge=1),
        ] = None,
        project_name: Annotated[
            str | None,
            Field(
                description=(
                    "Filter by project name (partial match, case-insensitive). "
                    "Resolves to project_id."
                )
            ),
        ] = None,
        task_id: Annotated[
            int | None,
            Field(description="Filter by task ID.", ge=1),
        ] = None,
        is_running: Annotated[
            bool | None,
            Field(description="Filter by running/stopped timer status."),
        ] = None,
        is_billable: Annotated[
            bool | None,
            Field(description="Filter by billable/non-billable status."),
        ] = None,
        is_billed: Annotated[
            bool | None,
            Field(description="Filter by invoiced status."),
        ] = None,
        updated_since: Annotated[
            str | None,
            Field(
                description=(
                    "Only return entries updated after this datetime (ISO 8601)."
                )
            ),
        ] = None,
        fetch_all: Annotated[
            bool,
            Field(
                description=(
                    "Auto-fetch all pages (default: True). Set False for single page."
                )
            ),
        ] = True,
    ) -> HarvestTimeEntriesOut:
        """ONLY FOR LINE-BY-LINE DETAILS: Get individual time entry records (one per line).
        Use this ONLY when you need to see each entry's details (notes, duration per entry, etc).
        NEVER use this for calculating or showing total/aggregate hours.

        IMPORTANT — CONFIRM WITH THE USER BEFORE CALLING THIS TOOL.
        This tool is expensive: it paginates through ALL matching time entries from the
        Harvest API, which can trigger rate limits and return very large payloads.
        Always ask the user for confirmation and narrow filters before proceeding.

        PREFER ALTERNATIVES — Do NOT use for totals, summaries, or aggregations:
        - Hours by client/project/user/task → use harvest_get_time_total_by_* tools
        - Hours filtered across multiple dimensions → use harvest_get_time_total_multi_filter
        - Planned vs tracked comparison → use harvest_get_planned_vs_tracked
        Only use this tool when the user explicitly needs individual time entry records
        (e.g., line-item details, notes, running timers, or per-entry metadata).

        BEST PRACTICES TO REDUCE COST:
        - Always apply the narrowest possible date range (start_date / end_date).
        - Filter by user, client, or project whenever possible.
        - Avoid broad or open-ended queries.

        WRONG USE CASES (DON'T USE THIS TOOL FOR):
        - "How many hours did X work?" → use harvest_get_time_total_multi_filter
        - "Total hours in X on Y" → use harvest_get_time_total_multi_filter
        - "Time summary for X" → use harvest_get_time_total_multi_filter

        Keywords: entries, time entries, logs, line items, individual records.
        """
        today = date.today().isoformat()
        if start_date is None:
            start_date = today
        if end_date is None:
            end_date = today

        params = {}

        if user_id is not None or user_name is not None:
            user = await resolve_user(user_id, user_name)
            user_id = user.id

        if client_id is not None or client_name is not None:
            client = await resolve_client(client_id, client_name)
            client_id = client.id

        if project_id is not None or project_name is not None:
            project = await resolve_project(project_id, project_name)
            project_id = project.id

        if user_id is not None:
            params["user_id"] = str(user_id)
        if client_id is not None:
            params["client_id"] = str(client_id)
        if project_id is not None:
            params["project_id"] = str(project_id)
        if task_id is not None:
            params["task_id"] = str(task_id)
        params["from"] = start_date
        params["to"] = end_date
        if is_running is not None:
            params["is_running"] = "true" if is_running else "false"
        if is_billable is not None:
            params["is_billable"] = "true" if is_billable else "false"
        if is_billed is not None:
            params["is_billed"] = "true" if is_billed else "false"
        if updated_since is not None:
            params["updated_since"] = updated_since

        response = await fetch_time_entries_response(params, fetch_all=fetch_all)

        entries = parse_list(HarvestTimeEntry, response.get("time_entries", []))
        return HarvestTimeEntriesOut(
            time_entries=to_out_list(HarvestTimeEntryOut, entries),
            total_entries=response.get("total_entries", len(entries)),
            per_page=response.get("per_page"),
            total_pages=response.get("total_pages"),
            next_page=response.get("next_page"),
            previous_page=response.get("previous_page"),
            page=response.get("page"),
            fetched_all_pages=bool(fetch_all),
        )
