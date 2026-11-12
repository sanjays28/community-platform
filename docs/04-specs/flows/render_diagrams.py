"""
Renders every Mermaid diagram in docs/04-specs/flows/*.md to SVG in docs/04-specs/flows/rendered/.
Each diagram must sit under a heading that starts with its id, for example "## D-07 Billing run".
A failed render means the diagram has a syntax error: fix it before committing.

Requirements: Node.js and @mermaid-js/mermaid-cli (npx mmdc), and a Chrome or Chromium browser.
Run:  python docs/04-specs/flows/render_diagrams.py [--chrome /usr/bin/google-chrome]
"""
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "rendered")


def blocks(path):
    text = open(path, encoding="utf-8").read()
    heading = None
    for m in re.finditer(r"^## (D-\d+)[^\n]*$|```mermaid\n(.*?)```", text, re.S | re.M):
        if m.group(1):
            heading = m.group(1)
        elif m.group(2):
            if not heading:
                raise SystemExit(f"{path}: mermaid block without a D-nn heading")
            yield heading, m.group(2)
            heading = None


def main():
    chrome = "/usr/bin/google-chrome"
    if "--chrome" in sys.argv:
        chrome = sys.argv[sys.argv.index("--chrome") + 1]
    os.makedirs(OUT, exist_ok=True)
    cfg = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    json.dump({"executablePath": chrome, "args": ["--no-sandbox"]}, cfg)
    cfg.close()
    seen, failed = set(), []
    for name in sorted(os.listdir(HERE)):
        if not name.endswith(".md") or name == "README.md":
            continue
        for did, src in blocks(os.path.join(HERE, name)):
            if did in seen:
                raise SystemExit(f"duplicate diagram id {did}")
            seen.add(did)
            with tempfile.NamedTemporaryFile("w", suffix=".mmd", delete=False) as f:
                f.write(src)
            target = os.path.join(OUT, did + ".svg")
            r = subprocess.run(["npx", "mmdc", "-p", cfg.name, "-i", f.name, "-o", target, "-b", "white"], capture_output=True, text=True)
            if r.returncode != 0 or not os.path.exists(target):
                failed.append((did, name, (r.stderr or r.stdout)[-400:]))
            else:
                print("ok", did, name)
    if failed:
        for f in failed:
            print("FAILED", f[0], f[1], f[2])
        sys.exit(1)
    print(len(seen), "diagrams rendered")


if __name__ == "__main__":
    main()
