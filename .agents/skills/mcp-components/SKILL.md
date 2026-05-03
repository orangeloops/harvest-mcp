---
name: mcp-components
description: >
  Guides creation and modification of MCP tools, resources, prompts,
  registration wiring, component models, and component tests.
  Trigger: when editing MCP tools, resources, prompts, FastMCP registration,
  or registry coverage tests in any MCP server.
license: Apache-2.0
metadata:
  version: "1.0"
---
<!-- markdownlint-disable MD041 -->

## When to Use

Use this skill before writing code when the task touches:

- MCP tools, resources, prompts, apps, or their decorators.
- FastMCP component registration and provider/domain package wiring.
- Component-facing input/output models or schemas.
- Tests that verify MCP registry coverage or component behavior.
- Local agent instructions for MCP component creation.

Do not use this skill for unrelated business logic, deployment-only work, or
non-MCP refactors.

## Critical Patterns

- Verify current project patterns before coding. Do not blindly paste generic MCP examples.
- Keep decorators inside an explicit registration function, never at module top level.
- Prefer one component per file and a package-level `register(mcp)` that wires components explicitly.
- Keep registration imports lazy when the project has auth/config/provider import cycles.
- Validate tool arguments at the boundary and raise `fastmcp.exceptions.ToolError` for user-facing validation failures.
- Return deliberate, typed `*Out` models from tools. Do not leak raw provider payloads unless that is the established contract.
- Return MCP-compatible resource payloads, normally through `core.helpers.models.as_resource`.
- Update server instructions, prompt text, or tool docstrings when a new or renamed tool changes how clients should choose tools.
- Add or update registry coverage tests so missing wiring fails fast.
- Ask only when the decision is product/architecture intent; discover repo facts by reading code first.
- Show tradeoffs when multiple component shapes are viable.

## Component Decision Table

| Need | MCP surface | Notes |
| --- | --- | --- |
| User asks the server to perform a callable action | Tool | Validate inputs and return a curated result. |
| Client needs a stable/readable data snapshot by URI | Resource | Keep URI shape predictable and serialization MCP-compatible. |
| Client needs reusable LLM workflow guidance | Prompt | Keep it focused, parameterized, and written for the model consuming it. |
| Client needs a rendered FastMCP app surface | App/provider | Register through the owning provider's explicit registration flow when apps are present. |
| Multiple components share lookup/validation | Handler/resolver | Centralize mutual-exclusion and ambiguity behavior. |
| Multiple components share upstream data access | Service | Keep I/O, parsing, cache, and provider calls outside tools. |

## Generic Tool Shape

```python
from __future__ import annotations

from typing import Annotated

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from core.helpers.models import to_out


def register(mcp: FastMCP) -> None:
    """Register the example tool."""

    @mcp.tool(
        name="provider_action_entity",
        annotations=ToolAnnotations(
            readOnlyHint=True,
            idempotentHint=True,
            openWorldHint=True,
        ),
        tags={"provider", "domain"},
        timeout=30.0,
    )
    async def action_entity(
        entity_id: Annotated[int, Field(ge=1, description="Entity ID")],
    ) -> EntityOut:
        """Describe the tool in terms useful to the LLM client."""
        if entity_id <= 0:
            raise ToolError("entity_id must be positive.")

        rich = await fetch_entity(entity_id)
        return to_out(EntityOut, rich)
```

Adapt names, annotations, tags, timeouts, and output projection to the current
repo. The pattern matters more than the exact symbols.

## Generic Resource Shape

```python
from __future__ import annotations

from fastmcp import FastMCP
from fastmcp.resources.base import ResourceResult

from core.helpers.models import as_resource


def register(mcp: FastMCP) -> None:
    """Register the entity resource."""

    @mcp.resource("provider://entities/{entity_id}", name="provider_entity")
    async def entity_resource(entity_id: int) -> ResourceResult:
        """Return a serializable entity snapshot."""
        payload = await get_entity_out(entity_id)
        return as_resource(payload)
```

Use the repo's `as_resource` wrapper for Pydantic-backed resources. Do not
change existing resource serialization as a side effect of unrelated work.

## Generic Prompt Shape

```python
from __future__ import annotations

from fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register the workflow prompt."""

    @mcp.prompt(name="provider_workflow_prompt")
    def provider_workflow_prompt(topic: str) -> str:
        """Guide the LLM through a common workflow."""
        return f"Use the relevant tools to summarize {topic}."
```

Prompts should describe workflow intent, tool-selection hints, and expected
output format. Keep them concise.

## Wiring Checklist

1. Create or update the component file under the provider/domain path.
2. Ensure decorators live inside `register(mcp)`.
3. Re-export the component register function from the local package.
4. Wire the domain/provider `register(mcp)` function if needed.
5. Update LLM routing instructions, prompts, or tool docstrings when tool choice changes.
6. Add or update unit/integration tests for the component behavior.
7. Run registry coverage tests for MCP visibility.
8. Do not run builds when repository instructions forbid builds.

## Guardrails to Prefer

- AST-based tests that collect declared MCP decorators and compare them with the runtime registry.
- Tests that fail on top-level `@mcp.tool`, `@mcp.resource`, or `@mcp.prompt` decorators.
- Tests that fail when a component file has MCP decorators but no `register(mcp)` function.
- Documentation rules that avoid hardcoded component counts when tests can derive them.

## Commands

```bash
# Targeted MCP registry guardrail; replace with the repo's registry test path(s).
uv run pytest <registry-test-path>

# Unit slice when component logic changes.
uv run pytest -m unit

# Static check when Python tests or component files change.
uv run ruff check <changed-python-files>
```

Follow the repository-level instruction if it forbids builds or broader commands.
