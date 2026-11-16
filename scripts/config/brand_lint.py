#!/usr/bin/env python3
"""Block hard-coded brand names and raw colours in application code (ADR-0005).

Run in CI from the repository root:
    python scripts/config/brand_lint.py config backend web mobile packages

Forbidden outside config/ and generated token files:
  - the product name, short name, former names and partner names from config/ (case-insensitive)
  - raw colour values (#abc, #aabbcc, #aabbccdd, rgb(), rgba(), hsl(), hsla()) in code and style files;
    three-digit numbers such as issue references (#123) are ignored in Python files only
A line may opt out with the comment text "brand-lint: allow" and a reason; reviewers check every use.
Exit code 0 = clean, 1 = violations found.
"""
import json, os, re, sys

CODE_EXT = {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".css", ".scss", ".html", ".jinja", ".j2", ".json", ".yaml", ".yml", ".md"}
COLOR_EXT = {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".css", ".scss", ".html", ".jinja", ".j2"}
SKIP_DIRS = {"node_modules", ".venv", ".next", "__pycache__", ".git", ".expo"}
# Deliberate difference from the starter copy (W1-S0-06): the starter skipped every folder named "generated" at any depth,
# which could hide a raw colour or the product name in hand-written code. Only the token build output is skipped, by exact path.
# Folders named build, dist and coverage are no longer skipped either (hand-written code can live there), and a file that cannot
# be read is now a violation instead of being skipped silently. This can only make the lint stricter, never skip more than the starter did.
GENERATED_DIRS = {"packages/config/generated"}
COLOR_RE = re.compile(r"(?<![\w&])#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b|\b(?:rgb|rgba|hsl|hsla)\s*\(")

def names(config_dir):
    b = json.load(open(os.path.join(config_dir, "platform", "brand.json"), encoding="utf-8"))
    out = {b["product"]["name"], b["product"]["short_name"], *b.get("former_names", [])}
    pdir = os.path.join(config_dir, "partners")
    if os.path.isdir(pdir):
        for slug in os.listdir(pdir):
            p = os.path.join(pdir, slug, "brand.json")
            if os.path.exists(p) and not slug.startswith("_"):
                pb = json.load(open(p, encoding="utf-8")).get("product", {})
                out |= {v for v in (pb.get("name"), pb.get("short_name")) if v}
    return sorted(n for n in out if n and len(n) >= 3)

def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    config_dir, roots = argv[1], argv[2:]
    words = names(config_dir)
    name_re = re.compile("|".join(re.escape(w) for w in words), re.IGNORECASE) if words else None
    found = 0
    for root in roots:
        for dp, dns, fns in os.walk(root):
            dns[:] = [
                d for d in dns
                if d not in SKIP_DIRS and os.path.normpath(os.path.join(dp, d)).replace(os.sep, "/") not in GENERATED_DIRS
            ]
            for fn in fns:
                ext = os.path.splitext(fn)[1]
                if ext not in CODE_EXT:
                    continue
                path = os.path.join(dp, fn)
                try:
                    lines = open(path, encoding="utf-8").read().splitlines()
                except (UnicodeDecodeError, OSError) as exc:
                    print("%s:0: cannot read file, so it cannot be linted (%s)" % (path, type(exc).__name__))
                    found += 1
                    continue
                for i, line in enumerate(lines, 1):
                    if "brand-lint: allow" in line:
                        continue
                    if name_re and name_re.search(line):
                        print("%s:%d: brand name in code, use config (ADR-0005): %s" % (path, i, line.strip()[:120]))
                        found += 1
                    if ext in COLOR_EXT and any(not (ext == ".py" and m.group(0)[1:].isdigit() and len(m.group(0)) == 4) for m in COLOR_RE.finditer(line)):
                        print("%s:%d: raw colour value, use a theme token (ADR-0005): %s" % (path, i, line.strip()[:120]))
                        found += 1
    print("brand lint: %s" % ("clean" if not found else "%d violation(s)" % found))
    return 1 if found else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
