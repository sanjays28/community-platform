# Root commands. Works with GNU Make 3.81 (macOS default): plain targets, tabs, POSIX shell.
# Ports can be overridden: make dev APP_API_PORT=8001 APP_WEB_PORT=3001
APP_API_PORT ?= 8000
APP_WEB_PORT ?= 3000

.PHONY: setup dev test lint tokens check-config gen-client seed-demo services-up services-down services-status

setup:
	cd backend && uv sync
	pnpm install
	$(MAKE) tokens

# Starts the API and the web app; Ctrl-C stops both. Docker is not needed.
dev:
	@trap 'trap - INT TERM EXIT; kill 0' INT TERM EXIT; \
	(cd backend && exec uv run uvicorn app.main:app --reload --host 127.0.0.1 --port $(APP_API_PORT)) & \
	pnpm --filter @platform/web exec next dev -H 127.0.0.1 -p $(APP_WEB_PORT) & \
	wait

test:
	cd backend && uv run pytest -q
	pnpm -r --if-present test

lint:
	cd backend && uv run ruff check . && uv run ruff format --check . && uv run mypy app tests
	pnpm -r --if-present lint
	pnpm -r --if-present typecheck

# Rebuilds the design tokens and config types from config/ (ADR-0005). Commit the result.
tokens:
	pnpm --filter @platform/config run tokens

# Validates config/ the way CI does. Needs the CI tool environment (jsonschema): see tools/ci/README.md.
check-config:
	python3 scripts/config/validate_config.py config
	python3 scripts/config/brand_lint.py config backend web mobile packages

# Regenerates the typed API client and the MSW mock handlers from docs/04-specs/api/openapi.yaml (ADR-0003). Commit the result.
gen-client:
	pnpm --filter @platform/api-client run generate
	pnpm --filter @platform/api-mocks run generate

# Regenerates the fictitious Sunrise Residency demo fixtures in packages/api-mocks/fixtures (W1-S0-05). Commit the result.
seed-demo:
	pnpm --filter @platform/api-mocks run seed-demo

# Local services (W1-S0-03, decision D-10): PostgreSQL 16 and a mail catcher in Docker, every port on 127.0.0.1 only.
# Needs Docker and a .env file made from .env.example (it holds names only; set APP_DB_PASSWORD yourself). `make dev` needs neither.
# Details: docs/06-operations/dev-environment.md. services-down keeps the database volume; nothing here deletes data.
services-up:
	docker compose --env-file .env -f infra/docker/docker-compose.yml up -d --wait

services-down:
	docker compose --env-file .env -f infra/docker/docker-compose.yml down

services-status:
	docker compose --env-file .env -f infra/docker/docker-compose.yml ps
