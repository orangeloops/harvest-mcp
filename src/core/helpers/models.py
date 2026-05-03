"""Helpers for working with Pydantic response models in services + tools.

Two layers of models live in the codebase:

- **Rich models** (e.g. ``HarvestClient``, ``ForecastUser``) mirror the
  full upstream OpenAPI schema. Services and the cache layer use these
  internally — every field the API knows about is preserved.
- **Out models** (e.g. ``HarvestClientOut``) are the LLM-facing
  projection: declared with ``extra="ignore"``, they only carry the
  curated subset of fields we want to expose through MCP tools.

Tools project rich → out at the return boundary via :func:`to_out` /
:func:`to_out_list`, which re-validate the rich model's dump through
the out class. ``extra="ignore"`` then silently drops every other
field, so the LLM never sees columns we did not opt into.

For MCP **resources**, FastMCP cannot auto-serialize Pydantic models
returned directly from a resource function (its ``ResourceResult``
constructor only accepts ``str``/``bytes``/``list[ResourceContent]``).
:func:`as_resource` wraps a typed ``*Out`` model in a ``ResourceResult``
so resources can build the typed payload as usual without sprinkling
``.model_dump()`` calls — ``ResourceContent`` does the JSON
serialization internally via ``pydantic_core.to_json``.

These helpers cover the boilerplate:
- ``parse_list`` / ``parse_one``: validate raw API dicts into rich
  models, with the list variant skipping bad rows so a single
  malformed payload cannot blow up an entire tool call.
- ``to_out`` / ``to_out_list``: project rich models into their
  matching ``*Out`` view class.
- ``as_resource``: wrap an Out model in a ``ResourceResult`` so MCP
  resources can return typed payloads without manual serialization.

Error handling intentionally follows the FastMCP recommendation: tools
``raise fastmcp.exceptions.ToolError("…")`` for explicit, user-facing
validation failures and let other ``Exception`` subclasses propagate
unchanged so FastMCP can surface them as MCP errors. We do not ship a
custom error response model — see https://gofastmcp.com/servers/tools#error-handling.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable
from typing import Any

from fastmcp.resources.base import ResourceContent, ResourceResult
from pydantic import BaseModel, ValidationError

logger = logging.getLogger(__name__)


def parse_list[ModelT: BaseModel](
    model: type[ModelT], items: list[dict[str, Any]]
) -> list[ModelT]:
    """Validate a list of dicts into a list of ``ModelT`` instances.

    Rows that fail validation are logged at WARN and skipped — a single
    malformed row from the upstream API will not blow up the whole tool.
    """
    parsed: list[ModelT] = []
    for index, item in enumerate(items):
        try:
            parsed.append(model.model_validate(item))
        except ValidationError as exc:
            logger.warning(
                "Skipping row %d while parsing %s: %s",
                index,
                model.__name__,
                exc,
            )
    return parsed


def parse_one[ModelT: BaseModel](model: type[ModelT], item: dict[str, Any]) -> ModelT:
    """Validate a single dict into a ``ModelT`` instance.

    Raises:
        ValueError: If the payload does not conform to the model schema.
    """
    try:
        return model.model_validate(item)
    except ValidationError as exc:
        raise ValueError(f"Malformed payload for {model.__name__}: {exc}") from exc


def to_out[ViewT: BaseModel](view_cls: type[ViewT], rich: BaseModel) -> ViewT:
    """Project a rich model into its LLM-facing ``view_cls``.

    Re-validates the rich model's JSON dump through ``view_cls`` so the
    output only carries the curated fields declared on the view. View
    classes are configured with ``extra="ignore"`` so any field not
    declared on the view is silently dropped.
    """
    return view_cls.model_validate(rich.model_dump(mode="json"))


def as_resource(payload: BaseModel) -> ResourceResult:
    """Wrap an Out model in a ``ResourceResult`` for MCP resources.

    FastMCP's resource layer cannot consume Pydantic models directly
    (``ResourceResult.contents`` only accepts ``str``/``bytes``/
    ``list[ResourceContent]``). This helper threads the typed Out
    through ``ResourceContent`` so the resource function still builds
    a typed Pydantic instance — serialization to JSON happens inside
    ``ResourceContent`` via ``pydantic_core.to_json``, no manual
    ``.model_dump()`` required at the call site.
    """
    return ResourceResult([ResourceContent(payload)])


def to_out_list[ViewT: BaseModel](
    view_cls: type[ViewT], rich_items: Iterable[BaseModel]
) -> list[ViewT]:
    """Apply :func:`to_out` to every model in ``rich_items``."""
    return [to_out(view_cls, item) for item in rich_items]
