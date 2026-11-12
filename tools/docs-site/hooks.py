"""MkDocs hooks for the CommunityOS documentation site.

The docs/ folder is the single source of truth. This file makes the site a pure reader on top of it:

1. Navigation is built from the folder tree at build time, so a new file under docs/ appears
   without editing mkdocs.yml, and no file can be left out of the menu.
2. The repository root files (START-HERE.md, CLAUDE.md, README.md) are added as pages without copying them.
3. Text files that are not markdown (json, yaml, sql, py, jsx) get a page each, so they are searchable and browsable.
4. Backticked file references such as `04-specs/schema/wave-1-schema.sql` become links when the file exists.

Nothing here writes into docs/.
"""
from __future__ import annotations

import os
import posixpath
import re

from mkdocs.structure.files import File

SECTION_TITLES = {
    "01-product": "1. Product requirements (BRD and PRD)",
    "02-business": "2. Business",
    "03-engineering": "3. Engineering",
    "04-specs": "4. Specifications",
    "05-delivery": "5. Delivery",
    "06-operations": "6. Operations",
    "07-security-compliance": "7. Security and compliance",
    "08-reference": "8. Reference",
    "09-discussions": "9. Discussions and history",
    "10-online-documents": "10. Online documents (archived copies)",
}

# Explicit labels where the page title alone would be ambiguous.
LABEL_OVERRIDES = {
    "00-index.md": "Master index",
    "10-online-documents/brd-and-prd-complete-lifecycle.md": "BRD and PRD, full (archived copy)",
    "10-online-documents/architecture-and-technical-design.md": "Architecture review (archived copy)",
    "10-online-documents/early-prd-draft.md": "Early PRD draft (archived copy)",
}

ROOT_PAGES = [
    ("START-HERE.md", "Start here: status and next steps"),
    ("CLAUDE.md", "CLAUDE.md: rules for Claude Code and gstack"),
    ("README.md", "Repository README"),
]
ROOT_PREFIX = "_repo/"
CODE_PREFIX = "_files/"
CODE_LANG = {".json": "json", ".yaml": "yaml", ".yml": "yaml", ".sql": "sql", ".py": "python", ".jsx": "jsx"}
BIG_FILE_BYTES = 100_000  # larger files are kept out of the search index
MAX_LABEL = 58

_state: dict = {}


def _read(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _first_h1(text: str) -> str | None:
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
        if not in_fence and line.startswith("# "):
            return line[2:].strip()
    return None


def _label(src_uri: str, text: str) -> str:
    if src_uri in LABEL_OVERRIDES:
        return LABEL_OVERRIDES[src_uri]
    title = _first_h1(text)
    if not title:
        stem = posixpath.splitext(posixpath.basename(src_uri))[0]
        title = re.sub(r"^\d+[-_]", "", stem).replace("-", " ").replace("_", " ").strip().capitalize()
    if len(title) > MAX_LABEL:
        title = title[: MAX_LABEL - 1].rstrip() + "…"
    return title


def _folder_title(name: str) -> str:
    if name in SECTION_TITLES:
        return SECTION_TITLES[name]
    return re.sub(r"^\d+[-_]", "", name).replace("-", " ").replace("_", " ").strip().capitalize()


def _fence_for(text: str) -> str:
    longest = max([len(m.group(0)) for m in re.finditer(r"`+", text)] or [0])
    return "`" * max(3, longest + 1)


def _tree(entries: list[tuple[str, str]], base: str = "", raw_names: bool = False) -> list:
    """entries: (src_uri, label). Returns an mkdocs nav list for everything under base."""
    here, folders = [], {}
    for uri, label in entries:
        rest = uri[len(base):]
        if "/" in rest:
            folders.setdefault(rest.split("/", 1)[0], []).append((uri, label))
        else:
            here.append((uri, label))

    def is_index(uri: str) -> bool:
        return posixpath.basename(uri).lower() in ("readme.md", "index.md", "00-index.md")

    here.sort(key=lambda e: (not is_index(e[0]), e[0]))
    nav: list = [{label: uri} for uri, label in here]
    for name in sorted(folders):
        title = name if raw_names else _folder_title(name)
        nav.append({title: _tree(folders[name], f"{base}{name}/", raw_names)})
    return nav


def on_files(files, config):
    docs_dir = config["docs_dir"]
    repo_root = os.path.dirname(os.path.abspath(config.config_file_path))

    # 1. Root files as generated pages.
    root_entries = []
    for name, label in ROOT_PAGES:
        path = os.path.join(repo_root, name)
        if not os.path.exists(path):
            continue
        text = _read(path)
        text = text.replace("](docs/", "](../")  # links written for the repository root
        uri = ROOT_PREFIX + name
        files.append(File.generated(config, uri, content=text))
        root_entries.append((uri, label))

    # 2. Pages for non-markdown text files under docs/.
    code_entries = []
    for dirpath, _dirs, filenames in os.walk(docs_dir):
        for fn in sorted(filenames):
            ext = os.path.splitext(fn)[1].lower()
            if ext not in CODE_LANG:
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, docs_dir).replace(os.sep, "/")
            body = _read(full)
            uri = f"{CODE_PREFIX}{rel}.md"
            raw_link = posixpath.relpath(rel, posixpath.dirname(uri))
            fence = _fence_for(body)
            front = "---\nsearch:\n  exclude: true\n---\n\n" if len(body.encode()) > BIG_FILE_BYTES else ""
            page = (
                f"{front}# {rel}\n\n"
                f"Source file in `docs/{rel}`. [Open the raw file]({raw_link}).\n\n"
                f"{fence}{CODE_LANG[ext]}\n{body.rstrip()}\n{fence}\n"
            )
            files.append(File.generated(config, uri, content=page))
            code_entries.append((uri, rel))

    # 3. Navigation from the markdown pages that already exist under docs/.
    md_entries = []
    for f in files.documentation_pages():
        uri = f.src_uri
        if uri.startswith((ROOT_PREFIX, CODE_PREFIX)):
            continue
        md_entries.append((uri, _label(uri, _read(f.abs_src_path))))
    md_entries.sort(key=lambda e: e[0])

    top_pages = [e for e in md_entries if "/" not in e[0]]
    nav: list = [{label: uri} for uri, label in top_pages]
    if root_entries:
        nav.append({"Repository root files": [{label: uri} for uri, label in root_entries]})
    nested = [e for e in md_entries if "/" in e[0]]
    nav.extend(_tree(nested))
    if code_entries:
        code_entries.sort()
        nav.append({"Source files (schema, API, config)": _tree(code_entries, CODE_PREFIX, raw_names=True)})
    config["nav"] = nav

    _state["uris"] = {f.src_uri for f in files}
    return files


_FENCE = re.compile(r"^\s*(```|~~~)")
_TOKEN = re.compile(r"(?<![\[`])`([A-Za-z0-9_.\-/]+\.(?:md|json|yaml|yml|sql|py|jsx))(#[A-Za-z0-9_\-]+)?`")


def _resolve(token: str, page_uri: str) -> str | None:
    uris = _state.get("uris", set())
    t = token[5:] if token.startswith("docs/") else token
    root_names = {n for n, _ in ROOT_PAGES}
    if t.startswith("../") and t[3:] in root_names:
        return ROOT_PREFIX + t[3:]
    if t in root_names and (ROOT_PREFIX + t) in uris and t not in uris:
        return ROOT_PREFIX + t
    for candidate in (t, posixpath.normpath(posixpath.join(posixpath.dirname(page_uri), t))):
        if candidate in uris:
            return candidate
        if (CODE_PREFIX + candidate + ".md") in uris:
            return CODE_PREFIX + candidate + ".md"
    # Tokens that drop the numeric folder prefix, e.g. specs/payments/direct-upi.md
    hits = [
        u for u in uris
        if not u.startswith((ROOT_PREFIX, CODE_PREFIX)) and (u.endswith("/" + t) or u.endswith("-" + t))
    ]
    if len(hits) == 1:
        return hits[0]
    hits = [
        u[len(CODE_PREFIX):-3] for u in uris
        if u.startswith(CODE_PREFIX) and (u[len(CODE_PREFIX):-3].endswith("/" + t) or u[len(CODE_PREFIX):-3].endswith("-" + t))
    ]
    if len(hits) == 1:
        return CODE_PREFIX + hits[0] + ".md"
    return None


def on_page_markdown(markdown, page, config, files):
    uri = page.file.src_uri
    if uri.startswith(CODE_PREFIX):
        return markdown
    out, in_fence = [], False
    page_dir = posixpath.dirname(uri)
    for line in markdown.split("\n"):
        if _FENCE.match(line):
            in_fence = not in_fence
            out.append(line)
            continue
        if in_fence:
            out.append(line)
            continue

        def repl(m: re.Match) -> str:
            target = _resolve(m.group(1), uri)
            if not target or target == uri:
                return m.group(0)
            rel = posixpath.relpath(target, page_dir or ".")
            return f"[`{m.group(1)}`]({rel}{m.group(2) or ''})"

        out.append(_TOKEN.sub(repl, line))
    return "\n".join(out)
