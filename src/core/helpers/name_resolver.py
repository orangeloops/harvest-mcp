"""Generic name resolution utility for entity lookups.

Eliminates duplicated find_X_by_name() logic across 8+ service files.
All use case-insensitive partial matching with ambiguity detection.

Works with both raw ``dict`` payloads and Pydantic ``BaseModel``
instances — fields are read via :func:`_get_field` which falls back
between attribute access and ``__getitem__`` so callers can pass either
shape.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Any

from fastmcp.exceptions import ToolError
from pydantic import BaseModel


def _get_field(item: Any, key: str) -> Any:
    """Read ``key`` from an item that can be a dict OR a Pydantic model."""
    if isinstance(item, BaseModel):
        return getattr(item, key, "")
    if isinstance(item, dict):
        return item.get(key, "")
    return getattr(item, key, "")


def resolve_by_name[T](
    items: Sequence[T],
    name: str,
    *,
    entity_type: str,
    match_fields: list[str] | Callable[[T], list[str]],
    format_item: Callable[[T], str],
) -> T:
    """Find exactly one item by case-insensitive partial name match.

    Args:
        items: Collection of items (dicts or Pydantic models) to search.
        name: Search term (case-insensitive partial match).
        entity_type: Human label for error messages (e.g. "client", "user").
        match_fields: Either a list of field names whose values are matched,
            or a callable that returns a list of match strings for an item.
        format_item: Callable that formats an item for the ambiguity listing.

    Returns:
        The single matching item.

    Raises:
        ToolError: If no match or multiple matches are found. ``ToolError``
            is used so FastMCP surfaces the message back to the MCP client.
    """
    name_lower = name.lower()
    matches: list[T] = []

    for item in items:
        if callable(match_fields):
            values = match_fields(item)
        else:
            values = [_get_field(item, f) for f in match_fields]

        if any(name_lower in str(v).lower() for v in values):
            matches.append(item)

    if not matches:
        raise ToolError(f"No {entity_type} found matching name: {name}")

    if len(matches) > 1:
        item_list = "\n".join(f"  - {format_item(m)}" for m in matches)
        raise ToolError(
            f"Multiple {entity_type}s found matching '{name}':\n{item_list}\n"
            f"Please provide a more specific name or use the {entity_type} ID directly."
        )

    return matches[0]
