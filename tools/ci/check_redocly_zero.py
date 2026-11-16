#!/usr/bin/env python3
"""Fails unless Redocly reports zero errors and zero warnings (W1-S0-02). Standard library only.

Usage: redocly lint ... --format=json | python3 tools/ci/check_redocly_zero.py
Exit 0 = zero errors and warnings, 1 = anything else (including unreadable output).
"""
import json
import sys


def evaluate(text):
    start = text.find("{")
    if start < 0:
        return ["no JSON found in the Redocly output"]
    try:
        data, _ = json.JSONDecoder().raw_decode(text[start:])
    except ValueError:
        return ["the Redocly output is not valid JSON"]
    totals = data.get("totals") if isinstance(data, dict) else None
    if not isinstance(totals, dict) or "errors" not in totals or "warnings" not in totals:
        return ["the Redocly output has no totals"]
    problems = []
    if totals["errors"]:
        problems.append(f"Redocly reported {totals['errors']} errors")
    if totals["warnings"]:
        problems.append(f"Redocly reported {totals['warnings']} warnings (zero allowed)")
    return problems


def main():
    problems = evaluate(sys.stdin.read())
    for p in problems:
        print(p)
    if not problems:
        print("Redocly: 0 errors, 0 warnings")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
