"""FastMCP server instance and shared application object."""

from fastmcp import FastMCP

from core.http_client import http_client_lifespan

# Enterprise: wire OAuth/PKCE auth here.
# Shared FastMCP app: lifespan closes pooled HTTP clients on shutdown.
mcp: FastMCP = FastMCP(
    "Harvest",
    lifespan=http_client_lifespan,
    instructions="""
        HARVEST AND FORECAST MCP ASSISTANT - ROUTING RULES

        RULE 1: HARVEST TRACKED TIME
        Use Harvest tools for clients, projects, project members, users, tasks,
        time entries, timers, and tracked-time totals.

        RULE 2: AGGREGATE HOURS
        Use harvest_get_time_total_multi_filter when the user wants one total
        filtered by multiple dimensions, such as user + project or client + user.
        Use harvest_get_time_total_by_client/project/user/task for grouped
        breakdowns by a single dimension.

        RULE 3: INDIVIDUAL ENTRIES
        Use harvest_get_time_entries when the user asks for entry-level details.
        Do not use entry listing just to calculate totals.

        RULE 4: FORECAST PLANNING
        Use Forecast tools for planned work, assignments, projects, clients,
        users, and capacity.

        RULE 5: BASIC PLANNED VS TRACKED
        Use harvest_get_planned_vs_tracked for a simple date-range comparison
        between Forecast planned assignment hours and Harvest tracked hours.
        """,
)
