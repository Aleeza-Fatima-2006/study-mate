.DEFAULT_GOAL := help
BACKEND := backend
FRONTEND := frontend

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-16s %s\n", $$1, $$2}'

setup: ## Install all dependencies (needs uv + pnpm) and create .env
	cd $(BACKEND) && uv sync
	cd $(FRONTEND) && pnpm install
	test -f .env || cp .env.example .env

db-up: ## Start Postgres + pgvector
	docker compose up -d db

pgadmin: ## Start pgAdmin (database browser) on http://localhost:5050
	docker compose --profile tools up -d pgadmin

db-down: ## Stop containers, pgAdmin included (keeps data)
	docker compose --profile tools down

migrate: ## Apply DB migrations
	cd $(BACKEND) && uv run alembic upgrade head

revision: ## Create a migration: make revision m="add users table"
	cd $(BACKEND) && uv run alembic revision --autogenerate -m "$(m)"

backend-dev: ## Run FastAPI with reload on :8000
	cd $(BACKEND) && uv run fastapi dev app/main.py --port 8000

frontend-dev: ## Run Next.js dev server on :3000
	cd $(FRONTEND) && pnpm dev

test: ## Run all tests
	cd $(BACKEND) && uv run pytest
	cd $(FRONTEND) && pnpm test --if-present

lint: ## Lint + typecheck everything
	cd $(BACKEND) && uv run ruff check . && uv run ruff format --check . && uv run mypy app
	cd $(FRONTEND) && pnpm lint && pnpm typecheck

format: ## Auto-format everything
	cd $(BACKEND) && uv run ruff check --fix . && uv run ruff format .
	cd $(FRONTEND) && pnpm format

.PHONY: help setup db-up pgadmin db-down migrate revision backend-dev frontend-dev test lint format
