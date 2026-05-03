"""Pydantic response models for the Harvest clients service."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class HarvestEmbeddedRef(BaseModel):
    """Generic ``{id, name}`` block embedded in Harvest payloads."""

    model_config = ConfigDict(extra="ignore")

    id: int
    name: str | None = None


class HarvestClient(BaseModel):
    """A single Harvest client as returned by the v2 API.

    OpenAPI ref: ``#/components/schemas/Client``. (Note: the OpenAPI spec
    marks every field as ``nullable: true`` for forward-compat, but in
    practice the API always returns ``id`` for persisted entities, so
    we type it as required to keep call sites simple.)
    """

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    id: int
    name: str | None = None
    is_active: bool | None = None
    address: str | None = None
    statement_key: str | None = None
    currency: str | None = None
    created_at: str | None = None
    updated_at: str | None = None


class HarvestPaginationLinks(BaseModel):
    """``PaginationLinks`` block shared by every list-style response."""

    model_config = ConfigDict(extra="ignore")

    first: str | None = None
    last: str | None = None
    previous: str | None = None
    next: str | None = None


class HarvestClientOut(BaseModel):
    """LLM-facing projection of ``HarvestClient`` (curated fields only)."""

    model_config = ConfigDict(extra="ignore")

    id: int
    name: str | None = None
    is_active: bool | None = None
    address: str | None = None
    currency: str | None = None


class HarvestClientsOut(BaseModel):
    """Wrapper for list-of-clients responses (``Clients`` schema).

    Tools project the upstream rich models (``HarvestClient``) into
    ``HarvestClientOut`` via ``to_out_list`` so the LLM only sees the
    curated subset.

    The OpenAPI fields (``per_page``, ``page``, ``links``…) come straight
    from the upstream payload. ``fetched_all_pages`` is an augmentation:
    our service auto-paginates by default, so this is almost always ``True``.
    """

    model_config = ConfigDict(extra="ignore")

    clients: list[HarvestClientOut] = Field(default_factory=list[HarvestClientOut])
    per_page: int | None = None
    total_pages: int | None = None
    total_entries: int | None = None
    next_page: int | None = None
    previous_page: int | None = None
    page: int | None = None
    links: HarvestPaginationLinks | None = None
    fetched_all_pages: bool = True


__all__ = [
    "HarvestClient",
    "HarvestClientOut",
    "HarvestClientsOut",
    "HarvestEmbeddedRef",
    "HarvestPaginationLinks",
]
