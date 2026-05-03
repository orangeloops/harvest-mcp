"""Log time entry workflow prompt."""

from fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.prompt(name="harvest_log_time_prompt")
    def log_time_prompt() -> str:
        """Log time in Harvest.

        This workflow guides you through the process of creating a time entry:
        1. Select project
        2. Select task for that project
        3. Enter date (when work was done)
        4. Enter hours spent
        5. Add optional notes
        6. Confirm and create entry

        Returns:
            Prompt instructions for the workflow
        """
        return """# Log Time Entry Workflow

    You are helping the user log a time entry in Harvest. Follow these steps:

    ## Step 1: Select Project
    Ask the user which project they want to log time for.
    Use the `harvest_get_projects` tool to show active projects, or ask them for a project name/ID.
    Example: "Which project did you work on?" or "Here are your active projects: [list]"

    ## Step 2: Select Task
    Once you have the project, ask which task they worked on.
    Use the `harvest_get_project_tasks` tool with the project_id to show available tasks.
    Example: "What task did you work on?" or "Here are available tasks for this project: [list]"

    ## Step 3: Enter Date
    Ask when they worked on this task.
    Expected format: YYYY-MM-DD (e.g., 2024-02-05)
    Validate the date is not in the future and is reasonable.

    ## Step 4: Enter Hours
    Ask how many hours they spent on this task.
    Validate: must be a positive number (can include decimals like 1.5, 2.5, etc.)

    ## Step 5: Notes (Optional)
    Offer to add optional notes about what they did.
    Example: "Anything else you'd like to note about this work?"

    ## Step 6: Create Entry
    Once all data is collected, use the `harvest_create_time_entry` tool with:
    - project_id: ID from step 1
    - task_id: ID from step 2
    - spent_date: Date from step 3 (YYYY-MM-DD format)
    - hours: Hours from step 4
    - notes: Notes from step 5 (if provided)

    Confirm the entry was created successfully and show the details."""
