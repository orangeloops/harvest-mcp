# AGENTS.md - harvest-mcp

Canonical instructions for AI agents working in this public repository.
`CLAUDE.md` is only a Claude Code adapter that imports this file.

## Non-negotiable working rules

- Never add `Co-Authored-By` or AI attribution to commits. Use conventional commits only.
- Never build after changes.
- When asking a question, stop and wait for the response. Do not continue with assumptions.
- Never agree with technical claims without verification. State that you will verify, then check code/docs first.
- If the user is wrong, explain why with evidence. If you were wrong, acknowledge it with proof.
- Always propose alternatives with tradeoffs when relevant.
- Verify technical claims before stating them. If unsure, investigate first.

## Communication style

- Use English for repository instructions, documentation, comments, and skill content unless the user explicitly requests another language.
- Keep communication warm, direct, and senior-architect level.
- Concepts > code. Good MCP work starts with clear contracts, not decorator cargo-culting.
- AI is a tool: the human leads, AI executes.
- Avoid shortcuts that make the public repo harder to learn from.

## Skills

Load the MCP component skill before MCP component work.

| Context | Skill |
| --- | --- |
| Creating or modifying MCP tools, resources, prompts, registration, or component tests | `.agents/skills/mcp-components/SKILL.md` |

## Project overview

Python MCP server built with FastMCP 3.2+ that exposes Harvest time tracking and
Forecast resource planning data through the Model Context Protocol.

This public edition supports local `stdio` only. Harvest requests use
`HARVEST_ACCOUNT_ID` and `HARVEST_ACCESS_TOKEN`. Forecast uses the same token;
its account ID is discovered via the Harvest identity API. There is no
MCP-level auth layer in this repo.

Runtime and tooling:

- Python `>=3.12`, managed with `uv`.
- Pydantic v2, pydantic-settings, httpx, pytest, pytest-httpx, ruff, pyright.
- Public developer flow is local only: install, run stdio, inspect, test, lint, typecheck.

## Architecture invariants

- Supported transport is `stdio` only.
- Authentication is Harvest personal access token configuration only.
- Do not add OAuth, PKCE, HTTP/SSE, Lambda, DynamoDB, MCP Apps, or web scraping to this repo.
- Keep Harvest writes limited to time entries and timers.
- All Harvest REST API JSON calls go through `harvest.api.harvest_request`.
- All Forecast REST API JSON calls go through `forecast.api.forecast_request`.
- Tool, resource, service, and handler code must not instantiate `httpx.AsyncClient` directly; use the managed `core.http_client` lifecycle.
- Harvest and Forecast must not share a single HTTP client instance. Use provider-specific managed clients.
- FastMCP is constructed once in `src/core/mcp_server.py` and registered via `src/core/app.py`.
- `src/harvest/__init__.py::register_harvest` and `src/forecast/__init__.py::register_forecast` keep provider/module imports inside the function body to avoid import cycles.
- Harvest registration order is cache, clients, projects, tasks, time entries, time totals, then users.
- Forecast registration order is assignments, cache, clients, projects, then users.

## Public product surface

Keep Harvest tools for clients, projects, project members, tasks, users, user
projects, time entries, timers, unsubmitted timesheets, basic time totals,
basic planned-vs-tracked, and cache refresh.

Keep Forecast tools for clients, projects, assignments, users, user capacity,
and cache refresh. Do not reintroduce roles, placeholders, or time-off tools.

Keep sample prompts/resources focused on first-run usefulness. Public prompts
cover logging time, starting a timer, and weekly summaries.

## MCP component conventions

Use the local `mcp-components` skill for detailed recipes. The short version:

- Component files expose `def register(mcp: FastMCP) -> None`.
- `@mcp.tool`, `@mcp.resource`, and `@mcp.prompt` decorators live inside `register`, never at module top level.
- One MCP component per file unless there is a clear, documented reason.
- Re-export component `register` functions from the package `__init__.py` and wire them from the provider/domain registration layer.
- Tools return curated Pydantic `*Out` models, not raw upstream payloads, unless an existing contract says otherwise.
- Resources return MCP-compatible `ResourceResult` payloads, normally through `core.helpers.models.as_resource`.
- Tool argument validation errors use `ToolError`; upstream API errors flow through `MCPAPIError` and FastMCP's normal error handling.
- If a tool supports entity lookup by ID and name, enforce mutually exclusive arguments through a shared resolver/handler.
- When adding or renaming a component, update tests and server instructions/docstrings that help MCP clients choose tools correctly.

## Configuration and environment

`src/core/config.py` is the only place that loads dotenv files. Load order:

1. `.env`
2. `.env.<APP_ENV>`
3. `.env.<APP_ENV>.local`

Rules:

- Do not call `load_dotenv` anywhere else.
- Shared settings live on `CoreSettings`.
- Harvest-specific settings live on `HarvestSettings` with `env_prefix="HARVEST_"`.
- Forecast has no env-backed settings module; the Forecast account ID is resolved in
  `forecast.config.get_forecast_credentials` via `core.accounts.discover_accounts`.
- Do not read environment variables ad hoc in business code; add settings fields instead.
- Never commit secrets. Local secrets belong in `.env.<APP_ENV>.local` files.

Important variables:

- `APP_ENV`
- `LOG_LEVEL`
- `HARVEST_ACCOUNT_ID`
- `HARVEST_ACCESS_TOKEN`

## Cache semantics

- The public cache is a simple in-memory TTL cache in `src/core/cache/cache_manager.py`.
- Keep the cache async because tools and services use async call paths.
- New cache buckets must be invalidatable by the relevant refresh-cache tool and covered by the small public tests when practical.
- Do not add disk, DynamoDB, request-context partitioning, or proximity-based TTL tuning here.

## Code style

- Python 3.12+ with type hints on public functions.
- Use absolute imports: `from core...`, `from harvest...`, and `from forecast...`; never `from src...`.
- Async I/O only; do not add sync wrappers around network/cache paths.
- Google-style docstrings for public APIs when useful.
- Comments explain intent, tradeoffs, or upstream quirks; they do not narrate obvious code.
- Do not use `print(...)` outside CLI scripts.
- Do not swallow exceptions silently. Log intentionally with context.

## Testing and verification

Useful commands:

```bash
uv sync --extra dev
uv run pytest -m unit
uv run ruff check .
uv run ruff format --check .
uv run pyright
```

Project rule: do not run build commands after changes.

Testing rules:

- Keep the public test suite small and illustrative.
- Unit tests should avoid real Harvest/Forecast calls; use monkeypatches or local service fakes.
- Keep at least one registry smoke test, one Harvest validation test, one Forecast validation test, one cache test, and one basic planned-vs-tracked test.
- Add tests when changing tool registration, validation, cache behavior, or planned-vs-tracked math.

## Common pitfalls

- Tool not visible: missing component `register` re-export or missing provider/domain registration call.
- Circular import: provider/module `register` imports were hoisted out of `register_harvest` or `register_forecast`.
- Forecast failures in stdio mode: the Harvest token lacks Forecast access, or identity API discovery did not return a Forecast account.
- Resource/tool serialization mismatch: returned object does not match what FastMCP expects; use `as_resource` for resources and `*Out` models for tools.
