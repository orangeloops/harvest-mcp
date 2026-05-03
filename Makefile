.PHONY: help install dev inspector test lint format-check typecheck check

install: ## Install development dependencies
	uv sync --extra dev

dev: ## Run the local stdio server
	uv run python server.py

inspector: ## Open MCP Inspector against the stdio server
	npx -y @modelcontextprotocol/inspector --transport stdio uv run server.py

test: ## Run the illustrative unit suite
	uv run pytest -m unit

lint: ## Run Ruff lint checks
	uv run ruff check .

format-check: ## Check formatting without modifying files
	uv run ruff format --check .

typecheck: ## Run Pyright
	uv run pyright

check: ## Run lint, format-check, typecheck, and tests
	uv run ruff check .
	uv run ruff format --check .
	uv run pyright
	uv run pytest -m unit

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-16s\033[0m %s\n", $$1, $$2}'

.DEFAULT_GOAL := help
