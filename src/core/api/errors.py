"""Shared exception types and helpers for API error handling."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import httpx


class MCPAPIError(Exception):
    """Typed API error with status code, retryable flag, and Retry-After hint.

    ``message`` is interpolated into ``str(exc)`` and propagates to the
    MCP client via FastMCP, so callers must sanitize the upstream
    response body through :func:`safe_error_message` before constructing
    this exception.

    Attributes:
        status_code: HTTP status code from the API response.
        provider: Provider name ("Harvest" or "Forecast").
        retryable: Whether the request can be retried (429, 5xx).
        message: Sanitized error message safe to surface to the client.
        retry_after: Seconds to wait before retrying, parsed from the
            ``Retry-After`` response header. ``None`` when absent.
    """

    def __init__(
        self,
        status_code: int,
        message: str,
        provider: str,
        retry_after: float | None = None,
    ) -> None:
        """Store HTTP metadata and compute whether the error may be retried."""
        self.status_code = status_code
        self.message = message
        self.provider = provider
        self.retry_after = retry_after
        self.retryable = status_code in (429, 500, 502, 503, 504)
        super().__init__(f"{provider} API ({status_code}): {message}")


_SAFE_FIELDS = ("error_description", "message", "error", "detail")
_MAX_MESSAGE_LENGTH = 300


def safe_error_message(response: httpx.Response) -> str:
    """Return a sanitized error summary for an upstream API response.

    The raw body is dropped because it can include internal IDs, echoes
    of the submitted payload, or HTML error pages. Callers should still
    log ``response.text`` at DEBUG for diagnostics.
    """
    content_type = response.headers.get("content-type", "").lower()
    if "application/json" in content_type:
        try:
            parsed = response.json()
        except (ValueError, json.JSONDecodeError):
            parsed = None
        if isinstance(parsed, dict):
            for key in _SAFE_FIELDS:
                value = parsed.get(key)
                if isinstance(value, str) and value:
                    return value[:_MAX_MESSAGE_LENGTH]
    return f"HTTP {response.status_code}"


def parse_retry_after(value: str | None) -> float | None:
    """Parse a ``Retry-After`` header value as seconds.

    Only the delta-seconds form is supported; HTTP-date forms return
    ``None`` so the retry layer falls back to exponential backoff.
    """
    if not value:
        return None
    try:
        seconds = float(value)
    except (TypeError, ValueError):
        return None
    if seconds < 0:
        return None
    return seconds
