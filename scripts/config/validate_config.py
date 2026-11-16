#!/usr/bin/env python3
"""Validate config/ (ADR-0005). Run in CI: python scripts/config/validate_config.py config

Checks:
  1. Every platform file matches its JSON Schema.
  2. Cross-file rules: plan modules, unique feature keys, locale default enabled;
     feature dependencies exist and have no cycles; every module is reachable by a plan
     or an add-on; presets name only real features and available languages (ADR-0007).
  3. Theme contrast: every pair in theme.checks.contrast_pairs meets its WCAG ratio,
     in every mode, for the platform theme and for every partner theme after merging.
  4. Partners: merged brand still matches the schema; partner hosts are unique.
  5. Asset files named in brand.json exist (skip with --allow-missing-assets).
  6. With --openapi: every API operation declares x-feature (null for core), every named feature
     is in the catalogue, and every guarded operation declares a 403 response.
Exit code 0 = pass, 1 = fail. Needs: jsonschema (already a dependency of the OpenAPI validator).
"""
import argparse, copy, json, os, sys
from jsonschema import Draft202012Validator, FormatChecker

FILES = ["brand", "theme", "locales", "plans", "features", "presets"]
errors = []

def fail(msg):
    errors.append(msg)

def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)

def merge(base, over):
    """Deep merge: dicts merge, everything else replaces. File metadata keys are ignored."""
    out = copy.deepcopy(base)
    for k, v in over.items():
        if k in ("$schema", "$comment", "partner"):
            continue
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out

def schema_check(name, data, schema, where):
    v = Draft202012Validator(schema, format_checker=FormatChecker())
    for e in sorted(v.iter_errors(data), key=lambda e: list(e.path)):
        fail("%s: %s at /%s" % (where, e.message, "/".join(str(p) for p in e.path)))

def luminance(hex6):
    r, g, b = (int(hex6[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lin = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)

def contrast(a, b):
    la, lb = sorted([luminance(a), luminance(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)

def resolve(colors, token):
    node = {"color": colors}
    for part in token.split("."):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return node.get("$value") if isinstance(node, dict) else None

def contrast_check(theme, where):
    for mode, m in theme["modes"].items():
        for pair in theme["checks"]["contrast_pairs"]:
            fg, bg = resolve(m["color"], pair["fg"]), resolve(m["color"], pair["bg"])
            if fg is None or bg is None:
                fail("%s %s: contrast pair %s on %s refers to a missing token" % (where, mode, pair["fg"], pair["bg"]))
                continue
            ratio = contrast(fg, bg)
            if ratio < pair["min_ratio"]:
                fail("%s %s: %s %s on %s %s is %.2f:1, needs %.1f:1" % (where, mode, pair["fg"], fg, pair["bg"], bg, ratio, pair["min_ratio"]))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config_dir")
    ap.add_argument("--allow-missing-assets", action="store_true")
    ap.add_argument("--openapi", help="also check that every x-feature in the API contract is a catalogue feature (ADR-0007)")
    a = ap.parse_args()
    root = a.config_dir
    schemas = {n: load(os.path.join(root, "schema", n + ".schema.json")) for n in FILES}
    cfg = {}
    for n in FILES:
        p = os.path.join(root, "platform", n + ".json")
        if not os.path.exists(p):
            fail("missing %s" % p)
            continue
        cfg[n] = load(p)
        schema_check(n, cfg[n], schemas[n], "platform/%s.json" % n)
    if errors:
        return report()

    # cross-file rules
    loc = cfg["locales"]
    if loc["default"] not in loc["enabled"]:
        fail("locales: default %s is not enabled" % loc["default"])
    if not set(loc["enabled"]) <= set(loc["available"]):
        fail("locales: enabled languages must be a subset of available")
    keys = [f["key"] for f in cfg["features"]["features"]]
    for k in set(keys):
        if keys.count(k) > 1:
            fail("features: duplicate key %s" % k)
    codes = [p["code"] for p in cfg["plans"]["plans"]]
    if len(codes) != len(set(codes)):
        fail("plans: duplicate plan code")
    for p in cfg["plans"]["plans"]:
        if "plt" not in p["modules"]:
            fail("plans: %s must include the plt module" % p["code"])
        if p["public"] and p["price_per_unit_paise"] is None:
            fail("plans: public plan %s needs a price" % p["code"])
    # feature catalogue rules (ADR-0007)
    feats = {f["key"]: f for f in cfg["features"]["features"]}
    for f in feats.values():
        for r in f["requires"]:
            if r not in feats:
                fail("features: %s requires unknown feature %s" % (f["key"], r))
        if f["kind"] == "module" and f["key"] != f["module"] + ".module":
            fail("features: module feature %s must be named %s.module" % (f["key"], f["module"]))
        if f["module"] == "plt" and f["kind"] == "module":
            fail("features: the plt module is core and cannot be a switchable feature")
    cycles = set()
    def visit(k, path):
        if k in path:
            loop = path[path.index(k):]
            cycles.add(tuple(sorted(loop)))
            return
        for r in feats.get(k, {}).get("requires", []):
            visit(r, path + [k])
    for k in feats:
        visit(k, [])
    for loop in sorted(cycles):
        fail("features: dependency cycle between %s" % ", ".join(loop))
    plan_modules = {m for p in cfg["plans"]["plans"] for m in p["modules"]}
    for f in feats.values():
        if f["kind"] == "module" and f["module"] not in plan_modules and f["addon"] is None:
            fail("features: module %s is in no plan and is not an add-on, so no society could ever get it" % f["key"])
    # presets
    pre = cfg["presets"]
    codes = [p["code"] for p in pre["presets"]]
    if pre["default"] not in codes:
        fail("presets: default %s is not a preset" % pre["default"])
    if len(codes) != len(set(codes)):
        fail("presets: duplicate preset code")
    for p in pre["presets"]:
        for k in p["features_on"] + p["features_off"]:
            if k not in feats:
                fail("presets: %s refers to unknown feature %s" % (p["code"], k))
        both = set(p["features_on"]) & set(p["features_off"])
        if both:
            fail("presets: %s switches %s both on and off" % (p["code"], ", ".join(sorted(both))))
        for lang in p.get("default_locales", []):
            if lang not in loc["available"]:
                fail("presets: %s uses unavailable language %s" % (p["code"], lang))
    contrast_check(cfg["theme"], "platform theme")

    if not a.allow_missing_assets:
        for k, rel in cfg["brand"]["assets"].items():
            if not os.path.exists(os.path.join(root, rel)):
                fail("brand.assets.%s: file %s not found" % (k, rel))

    # partners (level 3 white label)
    hosts = {}
    pdir = os.path.join(root, "partners")
    for slug in sorted(os.listdir(pdir)) if os.path.isdir(pdir) else []:
        bp, tp = os.path.join(pdir, slug, "brand.json"), os.path.join(pdir, slug, "theme.json")
        if os.path.exists(bp):
            pb = load(bp)
            for h in pb.get("partner", {}).get("hosts", []):
                if h in hosts:
                    fail("partners: host %s used by %s and %s" % (h, hosts[h], slug))
                hosts[h] = slug
            schema_check("brand", merge(cfg["brand"], pb), schemas["brand"], "partners/%s/brand.json (merged)" % slug)
        if os.path.exists(tp):
            merged = merge(cfg["theme"], load(tp))
            schema_check("theme", merged, schemas["theme"], "partners/%s/theme.json (merged)" % slug)
            contrast_check(merged, "partner %s theme" % slug)
    if a.openapi:
        import yaml
        spec = yaml.safe_load(open(a.openapi, encoding="utf-8"))
        for path, ops in spec.get("paths", {}).items():
            for method, op in ops.items():
                if not isinstance(op, dict):
                    continue
                if "x-feature" not in op:
                    fail("openapi: %s %s has no x-feature (use null for core)" % (method.upper(), path))
                    continue
                k = op["x-feature"]
                if k is not None and k not in feats:
                    fail("openapi: %s %s uses unknown feature %s" % (method.upper(), path, k))
                if k is not None and "403" not in op.get("responses", {}):
                    fail("openapi: %s %s is feature-guarded but does not declare 403" % (method.upper(), path))
    return report()

def report():
    if errors:
        print("config check FAILED (%d):" % len(errors))
        for e in errors:
            print("  - " + e)
        return 1
    print("config check passed")
    return 0

if __name__ == "__main__":
    sys.exit(main())
