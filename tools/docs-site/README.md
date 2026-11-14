# Documentation site

A reader for everything in `docs/`, with navigation and search. It is **generated** from `docs/`; nothing is copied or duplicated. `docs/` stays the single source of truth (ADR-0001) and is what Claude Code and gstack read.

## Rules

1. Edit only files under `docs/` (and the root `CLAUDE.md`, `START-HERE.md`, `README.md`). Never edit `site/`.
2. The online documents are archived, read-only mirrors in `docs/10-online-documents/`. If someone edits them online, export again and replace the mirror. The repository wins on any conflict.
3. Every new file under `docs/` must be listed in `docs/00-index.md`. The check fails otherwise.
4. No regression and no breaking change: `mkdocs build --strict` and the check must both pass before merging.

## Use

```bash
pip install -r tools/docs-site/requirements.txt
mkdocs serve                              # live preview at http://127.0.0.1:8000
mkdocs build --strict                     # writes site/ (open site/index.html from disk, no server needed)
python3 tools/docs-site/check_docs.py     # completeness check: nothing in docs/ is missing from the site
```

## Re-rendering the online diagrams

The four diagrams that markdown export drops live as JSX in `docs/10-online-documents/diagrams/source/` and as SVG next to it. To regenerate the SVG files:

```bash
cd tools/docs-site && npm install && node render_online_diagrams.mjs
```

## Hosting

Not decided (see D-12 in `docs/02-business/35-open-questions-decisions.md`). The docs hold pricing and strategy, so the site must never be public. CI builds it and keeps it as a downloadable artifact.

## CI

`.github/workflows/docs.yml` runs on every pull request and every push to `main`. It builds the site with `mkdocs build --strict`, runs `check_docs.py`, and uploads the site as the `docs-site` artifact (kept 14 days, readable only by people with access to the repository). It never deploys anything.

The CI tools are pinned with hashes in `tools/docs-site/requirements-ci.txt` (mkdocs 1.6.1, mkdocs-material 9.8.1, all resolved at least 7 days old). They are not project dependencies. To run the same steps locally:

```bash
uv venv /tmp/docs-venv && uv pip install --python /tmp/docs-venv/bin/python --require-hashes -r tools/docs-site/requirements-ci.txt
. /tmp/docs-venv/bin/activate && mkdocs build --strict && python3 tools/docs-site/check_docs.py
```

The site is uploaded only while the repository is private (the docs hold pricing and strategy). To refresh the pins, use the command in the header of `requirements-ci.txt` (it sets `--exclude-newer` to today minus 7 days), then review the diff.
