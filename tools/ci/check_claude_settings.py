#!/usr/bin/env python3
"""Checks that .claude/settings.json denies reading secret files and still lets .env.example be read.

Usage: check_claude_settings.py [path]   (default .claude/settings.json). Exit 0 = ok, 1 = problem.
Standard library only.
"""
import fnmatch
import json
import sys

REQUIRED = [
    "Read(**/.env)",
    "Read(**/.env.local)",
    "Read(**/.env.production)",
    "Read(**/.env.prod)",
    "Read(**/.env.dev)",
    "Read(**/.envrc)",
    "Read(**/*.env)",
    "Read(**/*.pem)",
    "Read(**/*.key)",
    "Read(**/*.tfvars)",
    "Read(**/terraform.tfstate*)",
    "Read(**/.npmrc)",
    "Read(**/.git-credentials)",
    "Read(~/.ssh/**)",
    "Read(~/.aws/**)",
    "Read(~/.kube/**)",
]
EXAMPLE_FILE = ".env.example"


def main(path: str) -> int:
    try:
        with open(path, encoding="utf-8") as fh:
            deny = json.load(fh).get("permissions", {}).get("deny", [])
    except (OSError, ValueError) as exc:
        print(f"cannot read {path}: {exc}")
        return 1
    problems = [f"missing deny rule: {r}" for r in REQUIRED if r not in deny]
    for rule in deny:
        if rule.startswith("Read(") and rule.endswith(")"):
            pattern = rule[len("Read(") : -1].removeprefix("**/")
            if fnmatch.fnmatch(EXAMPLE_FILE, pattern):
                problems.append(f"{rule} would also block {EXAMPLE_FILE}")
    for p in problems:
        print(p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ".claude/settings.json"))
