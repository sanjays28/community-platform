#!/usr/bin/env python3
"""Checks .github/dependabot.yml: the ecosystems, the 7-day cooldowns and the ignore rules that keep Python and PostgreSQL on their line.

  - uv, npm, github-actions, docker and docker-compose each have an entry with a 7-day cooldown.
  - The docker entry ignores the python image for minor and major updates (patch releases of Python 3.13 still arrive).
  - The docker-compose entry ignores the postgres image for major updates only: releases inside PostgreSQL 16 (16.16, 16.17) are
    PostgreSQL's minor releases and carry the fixes, so they must not be ignored.
  - Every ignore rule anywhere names its dependency (no wildcard) and its `update-types`, never only a dependency and never a
    `versions` range, and never covers patch updates: update-types rules do not touch security updates, but a bare rule could block
    them, and patch releases carry fixes.
  - The checker fails closed: an ignore section it cannot read (flow style such as `ignore: [{...}]`, a rule list at the same
    indent as `ignore:`, `update-types` before `dependency-name`, a second `ignore:` in one entry, tabs) is an error, because a rule
    it cannot read is a rule it cannot check.

Usage: check_dependabot.py [path]   (default .github/dependabot.yml). Exit 0 = ok, 1 = problem.
Standard library only (a line-based check, not a full YAML parse). Whole-line comments and trailing ` #` comments never count.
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
SHAPE = "{eco} has an ignore rule this check cannot read: write ignore: on its own line and start each rule with '- dependency-name:' indented under it (a block list)"


def ignore_rules(block: str) -> tuple[list[tuple[str, str]], bool]:
    """((dependency name, the rule's text) for each rule of the block's `ignore:` section, whether the section has a readable shape)."""
    rules: list[tuple[str, list[str]]] = []
    inside = False
    sections = 0
    readable = True
    for line in block.splitlines():
        if re.match(r"^\s*ignore\s*:", line):
            sections += 1
            if not re.match(r"^    ignore:\s*$", line):
                readable = False  # flow style, another indent, or a value on the same line
            else:
                inside = True
            continue
        if inside and re.match(r"^    \S", line):  # the next key of the entry ends the section
            inside = False
        if inside:
            start = RULE_START.match(line)
            if start:
                rules.append((start.group(1), [line]))
            elif rules:
                rules[-1][1].append(line)
    if sections > 1:
        readable = False
    if len(re.findall(r"dependency-name\s*:", block)) != len(rules):
        readable = False  # a rule that does not start the way this check expects
    return [(name, "\n".join(lines)) for name, lines in rules], readable and sections <= 1


def check_ignores(eco: str, blocks: list[str], problems: list[str]) -> None:
    found: dict[str, str] = {}
    for block in blocks:
        rules, readable = ignore_rules(block)
        if not readable:
            problems.append(SHAPE.format(eco=eco) + ("; more than one ignore section" if len(re.findall(r"(?m)^\s*ignore\s*:", block)) > 1 else ""))
        for name, text in rules:
            found[name] = text
            if not re.search(r"update-types\s*:", text):
                problems.append(f"ignore rule for {name} in {eco} has no update-types (a rule without them could block security updates)")
            if re.search(r"""["']?\bversions["']?\s*:""", text):
                problems.append(f"ignore rule for {name} in {eco} uses versions (use update-types)")
            if re.search(r"[*?]", name):
                problems.append(f"ignore rule for {name} in {eco} uses a wildcard (name the dependency)")
            if PATCH in UPDATE_TYPE.findall(text.split("update-types", 1)[-1]):
                problems.append(f"ignore rule for {name} in {eco} must not cover {PATCH} (patch releases carry fixes)")
    for dependency, (must_cover, must_not_cover) in REQUIRED_IGNORES.get(eco, {}).items():
        if dependency not in found:
            problems.append(f"{eco} has no ignore rule for {dependency}")
            continue
        covered = set(UPDATE_TYPE.findall(found[dependency].split("update-types", 1)[-1]))
        for update_type in must_cover:
            if update_type not in covered:
                problems.append(f"{eco} ignore rule for {dependency} must cover {update_type}")
        for update_type in must_not_cover:
            if update_type in covered:
                problems.append(f"{eco} ignore rule for {dependency} must not cover {update_type}")


def main(path: str) -> int:
    try:
        raw = open(path, encoding="utf-8", newline="").read()
    except OSError as exc:
        print(f"cannot read {path}: {exc}")
        return 1
    problems: list[str] = []
    lines = []
    for line in raw.replace("\r\n", "\n").splitlines():
        if line.lstrip().startswith("#"):
            continue  # whole-line comments never count
        if "\t" in line:
            problems.append("the file contains a tab (YAML does not allow tabs for indentation)")
        lines.append(re.sub(r"\s+#.*$", "", line))  # trailing comments never count
    text = "\n".join(lines)
    blocks = re.split(r"(?m)^  - package-ecosystem:", text)[1:]
    for eco in REQUIRED:
        found = [b for b in blocks if re.match(rf"""\s*["']{re.escape(eco)}["']""", b)]
        if not found:
            problems.append(f"no entry for {eco}")
            continue
        if not all(re.search(r"default-days:\s*7\b", b) for b in found):
            problems.append(f"{eco} has no 7-day cooldown")
        check_ignores(eco, found, problems)
    for block in blocks:  # an ignore rule in any other ecosystem must also follow the rules
        match = re.match(r"""\s*["']([^"']+)["']""", block)
        if match and match.group(1) not in REQUIRED:
            check_ignores(match.group(1), [block], problems)
    for p in dict.fromkeys(problems):
        print(p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ".github/dependabot.yml"))
