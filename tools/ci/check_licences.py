#!/usr/bin/env python3
"""Licence check against tools/ci/licences-allow.txt (W1-S0-02, Engineering 44). Standard library only.

Usage: check_licences.py --allow tools/ci/licences-allow.txt [--python-json FILE] [--js-json FILE]
  --python-json: output of `pip-licenses --format=json` (a list of {"Name", "Version", "License"})
  --js-json:     output of `pnpm licenses list --json` (an object: licence -> list of {"name", "versions"})
Exit 0 = every licence is allowed, 1 = a licence is not allowed, an input is empty or unreadable, or the allow file is invalid.
"""
import argparse
import fnmatch
import json
import sys


def parse_allow(lines):
    rules = []
    for number, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) != 4:
            raise ValueError(f"line {number}: expected 'kind | licence | packages | reason'")
        kind, lic, packages, reason = parts
        if kind not in ("allow", "exception"):
            raise ValueError(f"line {number}: kind must be allow or exception")
        if not lic:
            raise ValueError(f"line {number}: licence is empty")
        if not reason:
            raise ValueError(f"line {number}: every rule needs a reason")
        globs = [p.strip().lower() for p in packages.split(",") if p.strip()]
        if kind == "exception" and not globs:
            raise ValueError(f"line {number}: an exception must name its packages")
        rules.append((kind, lic, globs, reason))
    return rules


def normalise(name):
    return name.strip().lower().replace("_", "-")


def _split_top(expr, word):
    parts, depth, start = [], 0, 0
    token = f" {word} "
    i = 0
    while i < len(expr):
        c = expr[i]
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
        elif depth == 0 and expr.startswith(token, i):
            parts.append(expr[start:i])
            start = i + len(token)
            i = start - 1
        i += 1
    parts.append(expr[start:])
    return [p.strip() for p in parts]


def _balanced_outer(expr):
    if not (expr.startswith("(") and expr.endswith(")")):
        return False
    depth = 0
    for i, c in enumerate(expr):
        depth += c == "("
        depth -= c == ")"
        if depth == 0 and i < len(expr) - 1:
            return False
    return depth == 0


def licence_allowed(lic, package, rules):
    lic = (lic or "").strip()
    if not lic or lic.upper() == "UNKNOWN":
        return False
    name = normalise(package)
    for _kind, allowed, globs, _reason in rules:
        if allowed == lic and (not globs or any(fnmatch.fnmatch(name, g) for g in globs)):
            return True
    ors = _split_top(lic, "OR")
    if len(ors) > 1:
        return any(licence_allowed(p, package, rules) for p in ors)
    ands = _split_top(lic, "AND")
    if len(ands) > 1:
        return all(licence_allowed(p, package, rules) for p in ands)
    if _balanced_outer(lic):
        return licence_allowed(lic[1:-1], package, rules)
    return False


def check(python_rows, js_map, rules):
    problems = []
    for row in python_rows:
        if not licence_allowed(row.get("License"), row.get("Name", ""), rules):
            problems.append(f"python {row.get('Name')} {row.get('Version')}: licence {row.get('License')!r} is not on the allow list")
    for lic, packages in js_map.items():
        for pkg in packages:
            if not licence_allowed(lic, pkg.get("name", ""), rules):
                versions = ",".join(pkg.get("versions", []))
                problems.append(f"javascript {pkg.get('name')} {versions}: licence {lic!r} is not on the allow list")
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow", required=True)
    parser.add_argument("--python-json")
    parser.add_argument("--js-json")
    args = parser.parse_args(argv)
    try:
        with open(args.allow, encoding="utf-8") as fh:
            rules = parse_allow(fh.read().splitlines())
        python_rows, js_map = [], {}
        if args.python_json:
            with open(args.python_json, encoding="utf-8") as fh:
                python_rows = json.load(fh)
            if not python_rows:
                print("no Python packages were listed: refusing to pass an empty check")
                return 1
        if args.js_json:
            with open(args.js_json, encoding="utf-8") as fh:
                js_map = json.load(fh)
            if not any(js_map.values()):
                print("no JavaScript packages were listed: refusing to pass an empty check")
                return 1
        if not args.python_json and not args.js_json:
            print("give at least one of --python-json and --js-json")
            return 1
    except (OSError, ValueError) as exc:
        print(f"cannot run the licence check: {exc}")
        return 1
    problems = check(python_rows, js_map, rules)
    for p in problems:
        print(p)
    total = len(python_rows) + sum(len(v) for v in js_map.values())
    print(f"checked {total} packages, {len(problems)} not allowed")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
