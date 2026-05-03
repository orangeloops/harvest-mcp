"""Start work timer workflow prompt."""

from fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.prompt(name="harvest_start_work_prompt")
    def start_work_prompt() -> str:
        """Start a timer in Harvest.

        This workflow guides you through starting time tracking:
        1. Select project
        2. Select task for that project
        3. Confirm and start timer

        Returns:
            Prompt instructions for the workflow
        """
        return """# Start Work Timer Workflow

    You are helping the user start a timer for time tracking in Harvest. Follow these steps:

    ## Step 1: Select Project
    Ask the user which project they're starting work on.
    Use the `harvest_get_projects` tool to show active projects, or ask them for a project name/ID.
    Example: "Which project are you working on?" or "Here are your active projects: [list]"

    ## Step 2: Select Task
    Once you have the project, ask which task they're starting work on.
    Use the `harvest_get_project_tasks` tool with the project_id to show available tasks.
    Example: "What task are you working on?" or "Here are available tasks for this project: [list]"

    ## Step 3: Start Timer
    Once you have project and task confirmed, use the `harvest_start_timer` tool with:
    - project_id: ID from step 1
    - task_id: ID from step 2

    Confirm the timer was started successfully and show:
    - Project name
    - Task name
    - Start time

    ## Follow-up
    Remind the user to stop the timer when done with the task,
    or to log the time manually if the timer approach doesn't work for them."""
