#!/usr/bin/env python3
"""Logic of the ci-gate job (W1-S0-02): every job it depends on must have succeeded. Standard library only.

Reads the JSON of the workflow `needs` context from the environment variable NEEDS_JSON.
A failed, cancelled or skipped dependency fails the gate, and so does a gate with no dependencies.
Exit 0 = all succeeded, 1 = anything else.
"""
import json
import os
import sys


def evaluate(text):
    try:
        needs = json.loads(text)
    except (TypeError, ValueError):
        return ["the needs context is not valid JSON"]
    if not isinstance(needs, dict) or not needs:
        return ["the gate depends on no jobs"]
    problems = []
    for name, info in sorted(needs.items()):
        result = info.get("result") if isinstance(info, dict) else None
        if result != "success":
            problems.append(f"job '{name}' finished with result '{result}'")
    return problems


def main():
    problems = evaluate(os.environ.get("NEEDS_JSON", ""))
    for p in problems:
        print(p)
    if not problems:
        print("all required jobs succeeded")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
