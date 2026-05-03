"""Input validation helpers for MCP tools.

Provides early, clear error messages for invalid inputs before
they reach the Harvest/Forecast APIs.
"""

from __future__ import annotations

from datetime import datetime


def validate_date(value: str, field_name: str = "date") -> str:
    """Validate that a string is a valid YYYY-MM-DD date.

    Args:
        value: Date string to validate.
        field_name: Name used in error messages.

    Returns:
        The validated date string.

    Raises:
        ValueError: If the format is invalid.
    """
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(
            f"Invalid {field_name}: '{value}'. Expected YYYY-MM-DD format."
        ) from exc
    return value


def validate_positive_number(
    value: float | int, field_name: str = "value"
) -> float | int:
    """Validate that a number is positive (> 0).

    Args:
        value: Number to validate.
        field_name: Name used in error messages.

    Returns:
        The validated value.

    Raises:
        ValueError: If value <= 0.
    """
    if value <= 0:
        raise ValueError(f"{field_name} must be positive, got {value}.")
    return value


def validate_positive_int(value: int, field_name: str = "value") -> int:
    """Validate that an integer is positive (> 0).

    Args:
        value: Integer to validate.
        field_name: Name used in error messages.

    Returns:
        The validated value.

    Raises:
        ValueError: If value <= 0 or not an integer.
    """
    if value <= 0:
        raise ValueError(f"{field_name} must be a positive integer, got {value}.")
    return value
