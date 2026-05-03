"""Capacity and working-day helpers for time summary reports."""

from datetime import date, timedelta

from core.helpers.time import (
    DAY_NAMES,
    DEFAULT_WEEKLY_CAPACITY_SECONDS,
    DEFAULT_WORKING_DAYS,
    SECONDS_PER_HOUR,
)
from forecast.modules.users.services.models import ForecastWorkingDays


def normalized_working_days(
    working_days: ForecastWorkingDays | None,
) -> dict[str, bool]:
    """Return a `{day_name: bool}` map merged onto the default Mon–Fri."""
    if working_days is None:
        return dict(DEFAULT_WORKING_DAYS)

    normalized = dict(DEFAULT_WORKING_DAYS)
    for day in DAY_NAMES:
        value = getattr(working_days, day, None)
        if value is not None:
            normalized[day] = bool(value)
    return normalized


def count_working_days(
    start_date: date,
    end_date: date,
    working_days: ForecastWorkingDays | None,
) -> int:
    """Count working days in an inclusive date range."""
    normalized = normalized_working_days(working_days)
    count = 0
    current = start_date

    while current <= end_date:
        day_name = DAY_NAMES[current.weekday()]
        if normalized.get(day_name, False):
            count += 1
        current += timedelta(days=1)

    return count


def daily_capacity_hours(
    weekly_capacity: int | None,
    working_days: ForecastWorkingDays | None,
) -> float:
    """Compute a user's capacity in hours per working day."""
    normalized = normalized_working_days(working_days)
    capacity_seconds = weekly_capacity
    if capacity_seconds is None or capacity_seconds <= 0:
        capacity_seconds = DEFAULT_WEEKLY_CAPACITY_SECONDS

    weekly_hours = capacity_seconds / SECONDS_PER_HOUR
    working_days_count = sum(1 for value in normalized.values() if value) or 5
    return weekly_hours / working_days_count


def capacity_hours(
    weekly_capacity: int | None,
    working_days: ForecastWorkingDays | None,
    period_start: date,
    period_end: date,
) -> float:
    """Compute total capacity in hours for a period."""
    hours_per_day = daily_capacity_hours(weekly_capacity, working_days)
    num_working_days = count_working_days(period_start, period_end, working_days)
    return round(num_working_days * hours_per_day, 2)
