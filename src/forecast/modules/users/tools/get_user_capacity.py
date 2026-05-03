"""Get capacity details for a Forecast user."""

from typing import Annotated

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.date import parse_iso_date
from core.helpers.models import to_out
from core.helpers.time import DEFAULT_WEEKLY_CAPACITY_SECONDS, SECONDS_PER_HOUR
from forecast.modules.assignments.services.capacity_service import (
    count_working_days,
    daily_capacity_hours,
    normalized_working_days,
)
from forecast.modules.users.handlers.resolve_user import resolve_user
from forecast.modules.users.services.models import (
    ForecastUserCapacityOut,
    ForecastUserCapacityProfile,
    ForecastUserOut,
)


def register(mcp: FastMCP) -> None:
    """Register this component on the given FastMCP instance."""

    @mcp.tool(
        name="forecast_get_user_capacity",
        annotations=ToolAnnotations(
            readOnlyHint=True, idempotentHint=True, openWorldHint=True
        ),
        tags={"forecast", "users"},
        timeout=30.0,
    )
    async def get_user_capacity(
        start_date: Annotated[
            str | None,
            Field(
                description="Period start date (YYYY-MM-DD).",
                pattern=r"^\d{4}-\d{2}-\d{2}$",
            ),
        ] = None,
        end_date: Annotated[
            str | None,
            Field(
                description="Period end date (YYYY-MM-DD).",
                pattern=r"^\d{4}-\d{2}-\d{2}$",
            ),
        ] = None,
        user_id: Annotated[
            int | None,
            Field(description="Forecast user ID.", ge=1),
        ] = None,
        user_name: Annotated[
            str | None,
            Field(description="User name (partial match, case-insensitive)."),
        ] = None,
    ) -> ForecastUserCapacityOut:
        """Get user capacity profile and optional period capacity hours.

        Either ``user_id`` or ``user_name`` must be provided. When both
        ``start_date`` and ``end_date`` are provided, also returns
        ``period_capacity_hours`` for that range.
        """
        if (start_date and not end_date) or (end_date and not start_date):
            raise ToolError(
                "start_date and end_date must both be provided when "
                "querying period capacity"
            )

        user_data = await resolve_user(user_id, user_name)

        weekly_capacity_seconds = user_data.weekly_capacity
        working_days = user_data.working_days

        effective_weekly_capacity_seconds = (
            weekly_capacity_seconds
            if weekly_capacity_seconds is not None and weekly_capacity_seconds > 0
            else DEFAULT_WEEKLY_CAPACITY_SECONDS
        )
        normalized_days = normalized_working_days(working_days)
        working_days_count = (
            sum(1 for enabled in normalized_days.values() if enabled) or 5
        )
        weekly_hours = effective_weekly_capacity_seconds / SECONDS_PER_HOUR
        daily_hours = daily_capacity_hours(weekly_capacity_seconds, working_days)

        capacity_profile = ForecastUserCapacityProfile(
            weekly_capacity_seconds=effective_weekly_capacity_seconds,
            weekly_capacity_hours=round(weekly_hours, 2),
            working_days=normalized_days,
            working_days_count=working_days_count,
            daily_capacity_hours=round(daily_hours, 2),
        )

        period_capacity_hours: float | None = None
        if start_date and end_date:
            try:
                start_date_obj = parse_iso_date(start_date)
                end_date_obj = parse_iso_date(end_date)
            except ValueError:
                raise ToolError("start_date and end_date must be YYYY-MM-DD") from None

            if start_date_obj > end_date_obj:
                raise ToolError("start_date must be before or equal to end_date")

            working_days_in_period = count_working_days(
                start_date_obj, end_date_obj, working_days
            )
            period_capacity_hours = round(working_days_in_period * daily_hours, 2)

        return ForecastUserCapacityOut(
            start_date=start_date,
            end_date=end_date,
            user=to_out(ForecastUserOut, user_data),
            capacity_profile=capacity_profile,
            period_capacity_hours=period_capacity_hours,
        )
