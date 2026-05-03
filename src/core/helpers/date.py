"""ISO date parsing helpers for API and tool inputs."""

from datetime import date, datetime


def parse_iso_date(value: str) -> date:
    """Parse an ISO calendar date string ``YYYY-MM-DD`` into a :class:`~datetime.date`.

    Args:
        value: Date string in ``%Y-%m-%d`` format.

    Returns:
        Parsed :class:`~datetime.date`.

    Raises:
        ValueError: If ``value`` does not match the expected format.
    """
    return datetime.strptime(value, "%Y-%m-%d").date()
