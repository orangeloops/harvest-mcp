"""Time and capacity constants used by Forecast and planned-vs-tracked logic."""

# Seconds in one hour (used when converting API durations).
SECONDS_PER_HOUR = 3600

# Default weekly capacity in seconds (40 hours) when upstream data is absent.
DEFAULT_WEEKLY_CAPACITY_SECONDS = 144000

# Lowercase weekday names aligned with Forecast/Harvest day-key conventions.
DAY_NAMES = (
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
)

# Typical Monday–Friday working pattern for capacity calculations (values are booleans).
DEFAULT_WORKING_DAYS = {
    "monday": True,
    "tuesday": True,
    "wednesday": True,
    "thursday": True,
    "friday": True,
    "saturday": False,
    "sunday": False,
}
