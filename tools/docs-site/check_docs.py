#!/usr/bin/env python3
"""Completeness check for the documentation site. Fails if anything under docs/ is missing from the site.

Run from the repository root after `mkdocs build --strict`:
    python3 tools/docs-site/check_docs.py

Checks
1. Every markdown file under docs/ is listed in docs/00-index.md (so the index stays complete).
2. Every markdown file has a page in the built site (README.md becomes index.html).
3. Every json, yaml, sql, py and jsx file has a source page; every other file (images) is copied.
4. The repository root files (START-HERE.md, CLAUDE.md, README.md) are in the site.
5. The archived online documents carry their archive banner and every embedded diagram is present.
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DOCS = os.path.join(ROOT, "docs")
SITE = os.path.join(ROOT, "site")
CODE_EXT = {".json", ".yaml", ".yml", ".sql", ".py", ".jsx"}
errors: list[str] = []

if not os.path.isdir(SITE):
    sys.exit("site/ not found. Run `mkdocs build --strict` first.")

index_text = open(os.path.join(DOCS, "00-index.md"), encoding="utf-8").read()


def listed(rel: str) -> bool:
    """A file is listed if the index names it, or names a folder above it as its own backticked entry (e.g. `05-delivery/templates/`)."""
    if rel in index_text:
        return True
    parts = rel.split("/")[:-1]
    return any(f"`{'/'.join(parts[:i])}/`" in index_text for i in range(2, len(parts) + 1))


md = code = other = 0
for d, _dirs, files in os.walk(DOCS):
    for fn in sorted(files):
        full = os.path.join(d, fn)
        rel = os.path.relpath(full, DOCS).replace(os.sep, "/")
        ext = os.path.splitext(fn)[1].lower()
        if ext == ".md":
            md += 1
            if rel != "00-index.md" and not listed(rel):
                errors.append(f"not listed in docs/00-index.md: {rel}")
            html = rel[:-3] + ".html"
            if fn.lower() == "readme.md":
                html = os.path.join(os.path.dirname(rel), "index.html")
            if not os.path.exists(os.path.join(SITE, html)):
                errors.append(f"no page built for {rel}")
        elif ext in CODE_EXT:
            code += 1
            if not os.path.exists(os.path.join(SITE, "_files", rel + ".html")):
                errors.append(f"no source page for {rel}")
            if not os.path.exists(os.path.join(SITE, rel)):
                errors.append(f"raw file not copied: {rel}")
        else:
            other += 1
            if not os.path.exists(os.path.join(SITE, rel)):
                errors.append(f"asset not copied: {rel}")

for name in ("START-HERE.md", "CLAUDE.md", "README.md"):
    built = "index.html" if name == "README.md" else name[:-3] + ".html"
    if os.path.exists(os.path.join(ROOT, name)) and not os.path.exists(os.path.join(SITE, "_repo", built)):
        errors.append(f"root file not in site: {name}")

online = os.path.join(DOCS, "10-online-documents")
for fn in ("brd-and-prd-complete-lifecycle.md", "architecture-and-technical-design.md", "early-prd-draft.md"):
    p = os.path.join(online, fn)
    if not os.path.exists(p):
        errors.append(f"archived online document missing: {fn}")
    elif "Archived copy of an online document" not in open(p, encoding="utf-8").read():
        errors.append(f"archive banner missing: {fn}")
brd = os.path.join(online, "brd-and-prd-complete-lifecycle.md")
if os.path.exists(brd):
    text = open(brd, encoding="utf-8").read()
    if "embedded content" in text:
        errors.append("an embedded diagram placeholder is still in the exported BRD")
    for svg in ("product-map", "module-priorities", "society-lifecycle", "delivery-roadmap"):
        if f"diagrams/{svg}.svg" not in text:
            errors.append(f"diagram not shown in the BRD: {svg}")

if errors:
    print("DOCS CHECK FAILED")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print(f"DOCS CHECK OK: {md} markdown pages, {code} source files, {other} other assets, 3 root files")
