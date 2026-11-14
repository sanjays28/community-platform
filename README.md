# CommunityOS

Apartment and residents' association management platform for India. This repository is built with Claude Code and gstack.

Start here: `START-HERE.md` (what to do next), then `CLAUDE.md` and `docs/00-index.md`. Setup steps: `docs/05-delivery/phase-0-bootstrap.md`.

Documentation site (navigation and search over all of `docs/`): see `tools/docs-site/README.md`. Run `pip install -r tools/docs-site/requirements.txt && mkdocs serve`.

## Run locally

You need: `make`, `uv` (it installs Python 3.13 for `backend/`), Node 26 (see `.node-version`) and pnpm 12.18.0. Node 26 does not include corepack, so run `npm install -g corepack` and then `corepack enable`; the pnpm version is pinned in `package.json`. Docker is not needed yet.

```text
make setup    install backend and web dependencies
make dev      web at http://127.0.0.1:3000, API at http://127.0.0.1:8000/v1/health (Ctrl-C stops both)
make test     backend (pytest) and web (Vitest) tests
make lint     Ruff, mypy, ESLint and TypeScript checks
```

`make gen-client` and `make seed-demo` are placeholders that fail on purpose until tickets W1-S0-04 and W1-S0-05.
