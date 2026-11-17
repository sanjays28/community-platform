#!/usr/bin/env python3
"""Checks that .github/dependabot.yml covers uv, npm, github-actions, docker and docker-compose, each with a 7-day cooldown.

Usage: check_dependabot.py [path]   (default .github/dependabot.yml). Exit 0 = ok, 1 = problem.
Standard library only (a line-based check, not a full YAML parse).
"""
import re
import sys

REQUIRED = ["uv", "npm", "github-actions", "docker", "docker-compose"]


def main(path: str) -> int:
    try:
        raw = open(path, encoding="utf-8").read()
    except OSError as exc:
        print(f"cannot read {path}: {exc}")
        return 1
    text = "\n".join(line for line in raw.splitlines() if not line.lstrip().startswith("#"))  # comments never count
    blocks = re.split(r"(?m)^  - package-ecosystem:", text)[1:]
    problems = []
    for eco in REQUIRED:
        found = [b for b in blocks if re.match(rf"""\s*["']{re.escape(eco)}["']""", b)]
        if not found:
            problems.append(f"no entry for {eco}")
        elif not all(re.search(r"default-days:\s*7\b", b) for b in found):
            problems.append(f"{eco} has no 7-day cooldown")
    for p in problems:
        print(p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ".github/dependabot.yml"))
