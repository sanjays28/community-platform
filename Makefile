# Root commands. Works with GNU Make 3.81 (macOS default): plain targets, tabs, POSIX shell.
# Ports can be overridden: make dev APP_API_PORT=8001 APP_WEB_PORT=3001
APP_API_PORT ?= 8000
APP_WEB_PORT ?= 3000

.PHONY: setup dev test lint gen-client seed-demo

setup:
	cd backend && uv sync
	pnpm install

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

# Stubs: they fail on purpose so nobody mistakes them for success.
gen-client:
	@echo "gen-client: not implemented until W1-S0-04" >&2; exit 1

seed-demo:
	@echo "seed-demo: not implemented until W1-S0-05" >&2; exit 1
