"""Request-scoped context for tracing and correlation.

Provides a ``request_id`` context variable that is set once per
top-level API call and propagated through retries, cache lookups,
and nested calls.  Use ``get_request_id()`` to read and
``new_request_id()`` to generate a fresh ID.
"""

from __future__ import annotations

import contextvars
import uuid

_REQUEST_ID_CTX: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "request_id", default=None
)
# Context-local correlation id for the current async call chain.


def get_request_id() -> str | None:
    """Return the current request ID, or None if not set."""
    return _REQUEST_ID_CTX.get()


def new_request_id() -> str:
    """Generate a new UUID4 request ID and store it in context."""
    rid = uuid.uuid4().hex[:12]
    _REQUEST_ID_CTX.set(rid)
    return rid
