"""Weekly timesheet summary workflow prompt."""

from fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.prompt(name="harvest_weekly_summary_prompt")
    def weekly_summary_prompt() -> str:
        """View and manage weekly timesheet summary.

        This workflow guides you through reviewing a weekly summary:
        1. Ask user which week to review (defaults to current week)
        2. Fetch time entries for that week
        3. Summarize hours by project
        4. Show totals
        5. Help with adjustments if needed

        Returns:
            Prompt instructions for the workflow
        """
        return """# Weekly Timesheet Summary Workflow

    You are helping the user review and manage their weekly timesheet in Harvest. Follow these steps:

    ## Step 1: Select Week
    Ask the user which week they want to review.
    Accept formats like:
    - "this week" / "current week" → use current week
    - "last week" → use previous week
    - A specific date → use the week containing that date
    - Or a date range in YYYY-MM-DD format

    Default to the current week if not specified.

    ## Step 2: Fetch Time Entries
    Use the `harvest_get_time_entries` tool with date filters to get entries for the selected week.
    Search for entries where:
    - spent_date >= start of week (Monday)
    - spent_date <= end of week (Sunday)

    ## Step 3: Summarize by Project
    Group the fetched entries by project and calculate:
    - Total hours per project
    - Number of entries per project
    - Date range covering the week

    Format as a table or summary, e.g.:
    ```
    Project                  | Hours  | Entries
    -----------------------  | ------ | -------
    Client Website Redesign  | 20.5   | 8
    Internal Tools Work      | 6.0    | 3
    Meeting / Planning       | 2.5    | 2
    TOTAL                    | 29.0   | 13
    ```

    ## Step 4: Check Against Target
    If the user has a target hours per week (you might ask), compare:
    - "You logged 29 hours this week (target: 40)"
    - Or if they're hourly: "You'll earn approximately $X this week"

    ## Step 5: Review Details
    Offer to show more details:
    - "Would you like to see individual entries?"
    - "Do you need to add or modify any entries?"
    - "Is there anything else you'd like to track?"

    ## Step 6: Help with Adjustments
    If the user wants to:
    - **Add entries**: Use the `harvest_log_time_prompt` workflow
    - **Modify existing**: Explain they may need to use Harvest directly
    - **See unsubmitted**: Use `harvest_get_unsubmitted_timesheets` to show entries awaiting approval

    ## Summary
    Once the review is complete, remind them:
    - When they need to submit their timesheet
    - Any outstanding tasks or unlogged hours
    - When their manager will review"""
