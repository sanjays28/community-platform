#!/usr/bin/env python3
"""Fails if a workspace package loses a script that CI relies on (W1-S0-02). Standard library only.

Replaces `pnpm -r --if-present`, which silently skips a missing script. Rules:
  every workspace package must define `typecheck`; @platform/web must also define `lint`, `test` and `build`;
  @platform/config must also define `test` and `tokens` (the token build that CI re-runs);
  @platform/api-client and @platform/api-mocks must also define `generate` and `test` (the generators that CI re-runs);
  @platform/api-mocks must also define `seed-demo` (the demo data generator that CI re-runs).
Usage: check_workspace_scripts.py [repository-root]   Exit 0 = ok, 1 = problem.
"""
import glob
import json
import os
import re
import sys

WEB_NAME = "@platform/web"
WEB_REQUIRED = ("lint", "test", "build")
CONFIG_NAME = "@platform/config"
CONFIG_REQUIRED = ("test", "tokens")
GENERATED_PACKAGES = ("@platform/api-client", "@platform/api-mocks")
GENERATED_REQUIRED = ("generate", "test")
MOCKS_NAME = "@platform/api-mocks"
MOCKS_REQUIRED = ("seed-demo",)


def workspace_globs(root):
    path = os.path.join(root, "pnpm-workspace.yaml")
    globs, in_packages = [], False
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.split("#", 1)[0].rstrip()
            if re.match(r"^packages:\s*$", line):
                in_packages = True
                continue
            if in_packages:
                m = re.match(r"^\s+-\s+['\"]?([^'\"]+)['\"]?\s*$", line)
                if m:
                    globs.append(m.group(1))
                elif line and not line.startswith(" "):
                    in_packages = False
    return globs


def check(root):
    problems = []
    try:
        globs = workspace_globs(root)
    except OSError as exc:
        return [f"cannot read pnpm-workspace.yaml: {exc}"]
    if not globs:
        return ["pnpm-workspace.yaml lists no packages"]
    found = 0
    names = []
    for pattern in globs:
        if pattern.startswith("!") or "**" in pattern:
            problems.append(f"unsupported workspace pattern '{pattern}' (negations and ** are not understood: fail closed)")
            continue
        for directory in sorted(glob.glob(os.path.join(root, pattern))):
            manifest = os.path.join(directory, "package.json")
            if not os.path.isfile(manifest):
                continue
            found += 1
            with open(manifest, encoding="utf-8") as fh:
                data = json.load(fh)
            name = data.get("name", os.path.relpath(directory, root))
            names.append(name)
            scripts = data.get("scripts", {})
            required = ("typecheck",) + (WEB_REQUIRED if name == WEB_NAME else ()) + (CONFIG_REQUIRED if name == CONFIG_NAME else ()) + (GENERATED_REQUIRED if name in GENERATED_PACKAGES else ()) + (MOCKS_REQUIRED if name == MOCKS_NAME else ())
            for script in required:
                if script not in scripts:
                    problems.append(f"{name} has no '{script}' script")
    if not found:
        problems.append("no workspace package.json files found")
    if WEB_NAME not in names:
        problems.append(f"{WEB_NAME} is not in the workspace (its lint, test and build steps would match nothing)")
    return problems


def main(argv=None):
    root = (argv or sys.argv[1:] or [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")])[0]
    problems = check(os.path.abspath(root))
    for p in problems:
        print(p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
