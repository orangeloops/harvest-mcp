"""Get unsubmitted timesheets."""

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
        name="harvest_get_unsubmitted_timesheets",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"harvest", "time_entries"},
        timeout=30.0,
    )
    async def get_unsubmitted_timesheets(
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
            Field(description="Filter by specific user ID.", ge=1),
        ] = None,
        user_name: Annotated[
            str | None,
            Field(description="Filter by user name (partial match, case-insensitive)."),
        ] = None,
        client_id: Annotated[
            int | None,
            Field(description="Filter by client ID.", ge=1),
        ] = None,
        client_name: Annotated[
            str | None,
            Field(
                description="Filter by client name (partial match, case-insensitive)."
            ),
        ] = None,
        project_id: Annotated[
            int | None,
            Field(description="Filter by project ID.", ge=1),
        ] = None,
        project_name: Annotated[
            str | None,
            Field(
                description="Filter by project name (partial match, case-insensitive)."
            ),
        ] = None,
        fetch_all: Annotated[
            bool,
            Field(description="Auto-fetch all pages (default: True)."),
        ] = True,
    ) -> HarvestTimeEntriesOut:
        """Get unsubmitted timesheets (time entries that haven't been submitted for approval).

        This function queries for time entries that are not yet
        closed/submitted, which typically means they are still editable
        and haven't been submitted for approval or invoicing. Defaults
        to today's date range.
        """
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

        today = date.today().isoformat()
        if start_date is None:
            start_date = today
        if end_date is None:
            end_date = today

        params["from"] = start_date
        params["to"] = end_date
        if user_id is not None:
            params["user_id"] = str(user_id)
        if client_id is not None:
            params["client_id"] = str(client_id)
        if project_id is not None:
            params["project_id"] = str(project_id)

        response = await fetch_time_entries_response(params, fetch_all=fetch_all)

        all_entries = parse_list(HarvestTimeEntry, response.get("time_entries", []))
        unsubmitted = [e for e in all_entries if not e.is_closed]

        return HarvestTimeEntriesOut(
            time_entries=to_out_list(HarvestTimeEntryOut, unsubmitted),
            total_entries=len(unsubmitted),
            fetched_all_pages=bool(response.get("fetched_all_pages", fetch_all)),
        )
