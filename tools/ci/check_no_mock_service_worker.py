#!/usr/bin/env python3
"""Fails if mock data or a mock service worker could ship (W1-S0-04). Standard library only.

Mock Service Worker (MSW) answers requests with mock data. In the browser it works through a script called mockServiceWorker.js,
served from a `public` folder. Mocks are for tests and demos only (ADR-0003): the web app has no mock switch yet, so nothing of
this may reach a build.

Fails when, anywhere under the root (node_modules, .git and .venv are skipped):
  - a file whose name starts with "mockServiceWorker" (any case) sits under a folder named `public` (any case, any depth);
  - a package.json has an `msw` entry with `workerDirectory` (what `npx msw init` writes);
  - a package.json under web/ or mobile/ lists `@platform/api-mocks` or `msw` as anything but a dev dependency
    (dependencies, optionalDependencies, peerDependencies);
  - a source file under web/ or mobile/ that is not a test file (name with .test. or .spec., or a folder named __tests__,
    test-support or tests) imports `@platform/api-mocks` or `msw`, names a path into the mock package (`api-mocks/fixtures`, `seed`, `src`,
    `scripts` or `generated`, W1-S0-05), or calls `setupWorker(` or `serviceWorker.register(`;
  - a package.json cannot be read or parsed (fail closed: it could hide any of the above).
Usage: check_no_mock_service_worker.py [ROOT]   (default: the repository root). Exit 0 = ok, 1 = found, 2 = ROOT is not a folder.
"""
import json
import os
import re
import sys

SKIP = {"node_modules", ".git", ".venv"}
APP_ROOTS = ("web", "mobile")
SOURCE_SUFFIXES = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts")
TEST_FOLDERS = {"__tests__", "test-support", "tests", "test"}
MOCK_PACKAGES = ("@platform/api-mocks", "msw")
NON_DEV_FIELDS = ("dependencies", "optionalDependencies", "peerDependencies")
IMPORT = re.compile(r"""(?:from\s+|import\s*\(\s*|import\s+|require\s*\(\s*)["'](@platform/api-mocks|msw)(?:/[^"']*)?["']""")
PATH_TO_MOCKS = re.compile(r"""["'`][^"'`]*(?:packages/)?api-mocks/(?:fixtures|seed|src|scripts|generated)\b[^"'`]*["'`]""")
WORKER_CALL = re.compile(r"\bsetupWorker\s*\(|\bserviceWorker\s*\.\s*register\s*\(")


def is_test_file(parts, name):
    return bool(TEST_FOLDERS & set(parts)) or ".test." in name or ".spec." in name


def check_manifest(path, rel, in_app, problems):
    try:
        with open(path, encoding="utf-8-sig") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        problems.append(f"{rel}: cannot read this package.json ({type(exc).__name__}), so it cannot be checked")
        return
    if not isinstance(data, dict):
        problems.append(f"{rel}: cannot read this package.json (not an object), so it cannot be checked")
        return
    msw = data.get("msw")
    if isinstance(msw, dict) and "workerDirectory" in msw:
        problems.append(f"{rel}: msw workerDirectory is set (written by `msw init`); no service worker may be registered yet")
    if in_app:
        for field in NON_DEV_FIELDS:
            section = data.get(field)
            if isinstance(section, dict):
                for name in MOCK_PACKAGES:
                    if name in section:
                        problems.append(f"{rel}: {name} is in {field}; the mocks may only be a dev dependency of an app")


def check_source(path, rel, problems):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except (OSError, UnicodeDecodeError):
        problems.append(f"{rel}: cannot read this source file, so it cannot be checked")
        return
    match = IMPORT.search(text)
    if match:
        problems.append(f"{rel}: app code imports {match.group(1)}; mocks are for tests only")
    match = PATH_TO_MOCKS.search(text)
    if match:
        problems.append(f"{rel}: app code reaches into the mock package by a path ({match.group(0).strip(chr(34) + chr(39))}); fixtures and the generator are for tests only")
    if WORKER_CALL.search(text):
        problems.append(f"{rel}: registers a service worker or starts a mock worker; no worker may ship")


def find(root):
    problems = []
    for folder, names, files in os.walk(root):
        names[:] = [n for n in names if n not in SKIP]
        rel_folder = os.path.relpath(folder, root)
        parts = [] if rel_folder == "." else rel_folder.split(os.sep)
        in_public = any(part.lower() == "public" for part in parts)
        in_app = bool(parts) and parts[0] in APP_ROOTS
        for name in files:
            path = os.path.join(folder, name)
            rel = os.path.relpath(path, root).replace(os.sep, "/")
            if in_public and name.lower().startswith("mockserviceworker"):
                problems.append(f"{rel}: a mock service worker file in a public folder would be served to visitors")
            if name == "package.json":
                check_manifest(path, rel, in_app, problems)
            elif in_app and name.endswith(SOURCE_SUFFIXES) and not is_test_file(parts, name):
                check_source(path, rel, problems)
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
    print("no mock service worker or mock import can ship")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
