"""Managed HTTP client lifecycle for provider-specific API requests."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import TYPE_CHECKING

import httpx
from fastmcp.server.lifespan import lifespan

if TYPE_CHECKING:
    from fastmcp import FastMCP

# Request timeouts: 30s overall, 5s to establish connection.
_DEFAULT_TIMEOUT = httpx.Timeout(30.0, connect=5.0)
# Connection pool sizing per logical client (Harvest vs Forecast vs identity).
_DEFAULT_LIMITS = httpx.Limits(max_connections=20, max_keepalive_connections=10)

# Lazily created ``AsyncClient`` instances keyed by logical ``client_id``.
_clients: dict[str, httpx.AsyncClient] = {}


def get_http_client(client_id: str) -> httpx.AsyncClient:
    """Return a managed AsyncClient for ``client_id``.

    The lifecycle is shared, but instances are intentionally separated by
    provider or auth surface so Harvest, Forecast, and identity requests
    do not share headers or connection pools.
    """
    client = _clients.get(client_id)
    if client is None:
        client = httpx.AsyncClient(
            timeout=_DEFAULT_TIMEOUT,
            limits=_DEFAULT_LIMITS,
        )
        _clients[client_id] = client
    return client


def get_harvest_http_client() -> httpx.AsyncClient:
    """Return the managed Harvest REST API client."""
    return get_http_client("harvest")


def get_forecast_http_client() -> httpx.AsyncClient:
    """Return the managed Forecast REST API client."""
    return get_http_client("forecast")


def get_identity_http_client() -> httpx.AsyncClient:
    """Return the managed Harvest identity API client."""
    return get_http_client("identity")


async def close_http_clients() -> None:
    """Close all managed HTTP clients and clear the registry."""
    clients = list(_clients.values())
    _clients.clear()
    for client in clients:
        await client.aclose()


@lifespan
async def http_client_lifespan(
    _server: FastMCP,
) -> AsyncIterator[dict[str, object]]:
    """Ensure managed HTTP clients are closed on server shutdown."""
    try:
        yield {}
    finally:
        await close_http_clients()
