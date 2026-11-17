#!/usr/bin/env python3
"""Checks .github/dependabot.yml: the ecosystems, the 7-day cooldowns and the ignore rules that keep Python and PostgreSQL on their line.

  - uv, npm, github-actions, docker and docker-compose each have an entry with a 7-day cooldown.
  - The docker entry ignores the python image for minor and major updates (patch releases of Python 3.13 still arrive).
  - The docker-compose entry ignores the postgres image for major updates only: releases inside PostgreSQL 16 (16.16, 16.17) are
    PostgreSQL's minor releases and carry the fixes, so they must not be ignored.
  - Every ignore rule anywhere names `update-types`, never only a dependency and never a `versions` range: update-types rules do not
    touch security updates, but a bare rule could block them.

Usage: check_dependabot.py [path]   (default .github/dependabot.yml). Exit 0 = ok, 1 = problem.
Standard library only (a line-based check, not a full YAML parse). Comment lines never count.
"""
import re
import sys

REQUIRED = ["uv", "npm", "github-actions", "docker", "docker-compose"]
MINOR, MAJOR, PATCH = "version-update:semver-minor", "version-update:semver-major", "version-update:semver-patch"
# ecosystem -> dependency -> (update types the rule must cover, update types it must not cover)
REQUIRED_IGNORES = {
    "docker": {"python": ((MINOR, MAJOR), (PATCH,))},
    "docker-compose": {"postgres": ((MAJOR,), (MINOR, PATCH))},
}
UPDATE_TYPE = re.compile(r"version-update:semver-(?:major|minor|patch)")
RULE_START = re.compile(r"""^\s*-\s+dependency-name:\s*["']?([^"'\s]+)["']?""")


def ignore_rules(block: str) -> list[tuple[str, str]]:
    """(dependency name, the rule's text) for each rule of the block's `ignore:` section."""
    rules: list[tuple[str, list[str]]] = []
    inside = False
    for line in block.splitlines():
        if re.match(r"^    ignore:\s*$", line):
            inside = True
            continue
        if inside and re.match(r"^    \S", line):  # the next key of the entry ends the section
            break
        if inside:
            start = RULE_START.match(line)
            if start:
                rules.append((start.group(1), [line]))
            elif rules:
                rules[-1][1].append(line)
    return [(name, "\n".join(lines)) for name, lines in rules]


def check_ignores(eco: str, blocks: list[str], problems: list[str]) -> None:
    found = {name: text for block in blocks for name, text in ignore_rules(block)}
    for block in blocks:
        for name, text in ignore_rules(block):
            if not re.search(r"update-types\s*:", text):
                problems.append(f"ignore rule for {name} in {eco} has no update-types (a rule without them could block security updates)")
            if re.search(r"\bversions\s*:", text):
                problems.append(f"ignore rule for {name} in {eco} uses versions (use update-types)")
    for dependency, (must_cover, must_not_cover) in REQUIRED_IGNORES.get(eco, {}).items():
        if dependency not in found:
            problems.append(f"{eco} has no ignore rule for {dependency}")
            continue
        covered = set(UPDATE_TYPE.findall(found[dependency]))
        for update_type in must_cover:
            if update_type not in covered:
                problems.append(f"{eco} ignore rule for {dependency} must cover {update_type}")
        for update_type in must_not_cover:
            if update_type in covered:
                problems.append(f"{eco} ignore rule for {dependency} must not cover {update_type}")


def main(path: str) -> int:
    try:
        raw = open(path, encoding="utf-8").read()
    except OSError as exc:
        print(f"cannot read {path}: {exc}")
        return 1
    text = "\n".join(line for line in raw.splitlines() if not line.lstrip().startswith("#"))  # comments never count
    blocks = re.split(r"(?m)^  - package-ecosystem:", text)[1:]
    problems: list[str] = []
    for eco in REQUIRED:
        found = [b for b in blocks if re.match(rf"""\s*["']{re.escape(eco)}["']""", b)]
        if not found:
            problems.append(f"no entry for {eco}")
            continue
        if not all(re.search(r"default-days:\s*7\b", b) for b in found):
            problems.append(f"{eco} has no 7-day cooldown")
        check_ignores(eco, found, problems)
    for block in blocks:  # an ignore rule in any other ecosystem must also follow the update-types rule
        match = re.match(r"""\s*["']([^"']+)["']""", block)
        if match and match.group(1) not in REQUIRED:
            check_ignores(match.group(1), [block], problems)
    for p in problems:
        print(p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ".github/dependabot.yml"))
