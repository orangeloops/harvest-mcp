# Harvest/Forecast MCP Server

Local open source MCP server for querying Harvest time tracking data and
Forecast planning data from Claude Desktop or any stdio-compatible MCP client.

This edition is intentionally small: it runs locally over stdio, uses a Harvest
personal access token, exposes the core Harvest and Forecast tools, includes a
basic in-memory cache, and ships with sample prompts/resources you can adapt.

## Open Source vs Enterprise

| Capability | Open Source | Enterprise |
| --- | --- | --- |
| Core Harvest tools (clients, projects, time entries, users) | Yes | Yes |
| Core Forecast tools (assignments, capacity, users) | Yes | Yes |
| OAuth 2.0 / PKCE authentication | No (API key) | Yes |
| Planned vs. tracked analysis | Basic | Advanced (multi-project, PTO-aware) |
| Caching layer | Basic | Multi-tier with TTL tuning |
| MCP Apps (deterministic WebViews) | No | Yes |
| Custom prompts & resources | Sample set | Tailored to client workflows |
| Deployment | Local (stdio) | AWS Lambda + API Gateway (HTTP/SSE) |
| Support | Community | Dedicated |

Enterprise-only features are not included here: OAuth/PKCE, Lambda/API Gateway,
MCP Apps, Harvest web scraping, DynamoDB/disk cache tiers, and advanced reporting.

## Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- A Harvest personal access token
- Your Harvest account ID
- Forecast is optional at the product level; when enabled for your org, the
  server discovers the Forecast account ID from the Harvest identity API.

## Setup

Install dependencies:

```bash
make install
```

Create your local secrets file:

```bash
cp .env.development.local.example .env.development.local
```

Then fill in:

```bash
HARVEST_ACCESS_TOKEN=your_personal_access_token
HARVEST_ACCOUNT_ID=your_account_id
```

Run the local stdio server:

```bash
make dev
```

## Claude Desktop

Use `claude-desktop-config-example.json` as a starting point. Update the
`--directory` value to the absolute path where you cloned this repository.

```json
{
  "mcpServers": {
    "Harvest": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "/path/to/harvest-mcp",
        "server.py"
      ],
      "env": {
        "HARVEST_ACCOUNT_ID": "your_harvest_account_id",
        "HARVEST_ACCESS_TOKEN": "your_harvest_personal_access_token"
      }
    }
  }
}
```

You can also inspect the server locally:

```bash
make inspector
```

## Tool Overview

Harvest tools include clients, projects, project members, tasks, users, user
projects, time entries, timers, unsubmitted timesheets, time totals, a basic
planned-vs-tracked comparison, and cache refresh.

Forecast tools include clients, projects, project assignments, user assignments,
users, user capacity, and cache refresh.

Sample prompts include logging time, starting work with a timer, and generating
a weekly summary. Sample resources expose common Harvest and Forecast lists.

## Development Commands

```bash
make help
make install
make dev
make inspector
make test
make lint
make format-check
make typecheck
make check
```

This public repo does not include deployment targets. Production HTTP/SSE,
OAuth, MCP Apps, and advanced reporting belong to the Enterprise edition.
