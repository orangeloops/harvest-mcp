"""Client data access with cache support.

Returns Pydantic models — see ``services/models.py``. The cache layer
keeps storing raw API dicts; parsing happens on every read.
"""

from __future__ import annotations

from typing import Any

from fastmcp.exceptions import ToolError

from core.api.pagination import fetch_all_pages
from core.helpers.models import parse_list, parse_one
from harvest.api import harvest_request
from harvest.modules.clients.cache.clients_cache import (
    get_cached_clients,
    set_cached_clients,
)
from harvest.modules.clients.services.models import HarvestClient


async def fetch_clients(
    is_active: bool | None = None, use_cache: bool = True
) -> list[HarvestClient]:
    """List clients with optional filtering, using cache when available."""
    raw_clients = await _fetch_raw_clients(use_cache=use_cache)

    if is_active is not None:
        raw_clients = [
            client for client in raw_clients if client.get("is_active") is is_active
        ]

    return parse_list(HarvestClient, raw_clients)


async def _fetch_raw_clients(use_cache: bool = True) -> list[dict[str, Any]]:
    """Internal: return the de-duplicated raw client dicts (cached)."""
    if use_cache:
        cached = await get_cached_clients(is_active=None)
        if cached is not None:
            return cached

    clients: list[dict[str, Any]] = []
    for active_flag in ("true", "false"):
        response = await fetch_all_pages(
            harvest_request, "clients", "clients", {"is_active": active_flag}
        )
        clients.extend(response.get("clients", []))

    clients_by_id: dict[int, dict[str, Any]] = {}
    for client in clients:
        client_id = client.get("id")
        if client_id is not None:
            clients_by_id[client_id] = client

    deduped = list(clients_by_id.values())
    await set_cached_clients(deduped)
    return deduped


async def find_client_by_id(
    client_id: int | str, use_cache: bool = True
) -> HarvestClient:
    """Find a client by ID. Raises ``ToolError`` if not found."""
    raw_clients = await _fetch_raw_clients(use_cache=use_cache)
    if isinstance(client_id, str) and client_id.isdigit():
        client_id = int(client_id)

    for client in raw_clients:
        if client.get("id") == client_id:
            return parse_one(HarvestClient, client)

    raise ToolError(f"No client found with ID: {client_id}")


async def find_client_by_name(name: str) -> HarvestClient:
    """Find a client by name. Raises ``ToolError`` if not found or ambiguous."""
    from core.helpers.name_resolver import resolve_by_name

    clients = await fetch_clients()
    return resolve_by_name(
        clients,
        name,
        entity_type="client",
        match_fields=["name"],
        format_item=lambda c: f"{c.name} (ID: {c.id})",
    )
