#!/usr/bin/env python3
"""Fails if a mock service worker could ship (W1-S0-04). Standard library only.

Mock Service Worker (MSW) intercepts requests in the browser through a script called mockServiceWorker.js. If that file sits in a
`public` folder it is served to every visitor and the app can silently answer with mock data. Mocks are for tests and demos only
(ADR-0003); the web app has no mock switch yet, so no such file may exist.

Fails when, anywhere under the root (node_modules, .git and .venv are skipped):
  - a file whose name starts with "mockServiceWorker" (any case) sits under a folder named `public`, at any depth; or
  - a package.json has an `msw` entry with `workerDirectory` (what `npx msw init` writes).
Usage: check_no_mock_service_worker.py [ROOT]   (default: the repository root). Exit 0 = ok, 1 = found, 2 = ROOT is not a folder.
"""
import json
import os
import sys

SKIP = {"node_modules", ".git", ".venv"}


def find(root):
    problems = []
    for folder, names, files in os.walk(root):
        names[:] = [n for n in names if n not in SKIP]
        parts = os.path.relpath(folder, root).split(os.sep)
        in_public = "public" in parts
        for name in files:
            rel = os.path.relpath(os.path.join(folder, name), root).replace(os.sep, "/")
            if in_public and name.lower().startswith("mockserviceworker"):
                problems.append(f"{rel}: a mock service worker file in a public folder would be served to visitors")
            if name == "package.json":
                try:
                    with open(os.path.join(folder, name), encoding="utf-8") as fh:
                        data = json.load(fh)
                except (OSError, ValueError):
                    continue
                msw = data.get("msw") if isinstance(data, dict) else None
                if isinstance(msw, dict) and "workerDirectory" in msw:
                    problems.append(f"{rel}: msw workerDirectory is set (written by `msw init`); no service worker may be registered yet")
    return problems


def main(argv):
    root = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
    if not os.path.isdir(root):
        print(f"check_no_mock_service_worker: {root} is not a folder")
        return 2
    problems = find(root)
    for line in problems:
        print(line)
    if problems:
        return 1
    print("no mock service worker in a public folder")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
