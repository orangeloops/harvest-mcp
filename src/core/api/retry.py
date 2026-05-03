"""Retry utility with exponential backoff for API requests."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable, Coroutine
from typing import Any

import httpx

from core.api.errors import MCPAPIError

logger = logging.getLogger(__name__)

# Retry policy defaults for upstream rate limits and transient failures.
_DEFAULT_MAX_RETRIES = 3
_DEFAULT_BASE_DELAY = 1.0


async def with_retry(
    fn: Callable[..., Coroutine[Any, Any, Any]],
    *args: Any,
    max_retries: int = _DEFAULT_MAX_RETRIES,
    base_delay: float = _DEFAULT_BASE_DELAY,
    **kwargs: Any,
) -> Any:
    """Execute an async function with retry on transient failures.

    Retries on MCPAPIError with retryable=True (429, 5xx) and
    httpx.TransportError (network failures). Honors Retry-After
    header for 429 responses.

    Args:
        fn: Async function to call.
        *args: Positional arguments for fn.
        max_retries: Maximum number of retry attempts.
        base_delay: Base delay in seconds (doubles each retry).
        **kwargs: Keyword arguments for fn.

    Returns:
        The return value of fn.

    Raises:
        MCPAPIError: If all retries are exhausted or error is not retryable.
        httpx.TransportError: If all retries are exhausted.
    """
    last_exception: Exception | None = None

    for attempt in range(max_retries + 1):
        try:
            return await fn(*args, **kwargs)
        except MCPAPIError as exc:
            last_exception = exc
            if not exc.retryable or attempt == max_retries:
                raise
            delay = _compute_delay(exc, attempt, base_delay)
            logger.warning(
                "Retry %d/%d for %s API (%d): waiting %.1fs",
                attempt + 1,
                max_retries,
                exc.provider,
                exc.status_code,
                delay,
            )
            await asyncio.sleep(delay)
        except httpx.TransportError as exc:
            last_exception = exc
            if attempt == max_retries:
                raise
            delay = base_delay * (2**attempt)
            logger.warning(
                "Retry %d/%d for transport error: %s, waiting %.1fs",
                attempt + 1,
                max_retries,
                exc,
                delay,
            )
            await asyncio.sleep(delay)

    raise last_exception  # type: ignore[misc]


def _compute_delay(exc: MCPAPIError, attempt: int, base_delay: float) -> float:
    """Compute retry delay, honoring the upstream ``Retry-After`` header."""
    if exc.retry_after is not None:
        return exc.retry_after
    return base_delay * (2**attempt)
