#!/usr/bin/env python3
"""Fails if anything marked `deprecated: true` in the BASE contract is missing from the HEAD contract (W1-S0-04).

Why: oasdiff treats the removal of a deprecated item after a passed `x-sunset` date as "sanctioned" and never reports it,
so no severity setting can make it fail. v1 is additive only (CLAUDE.md, ADR-0003): deprecating stays allowed, removing
never. Removing something that was NOT deprecated is left to oasdiff (see check_openapi_breaking.sh).

Usage: check_deprecated_removals.py BASE_FILE HEAD_FILE
Exit codes: 0 = nothing deprecated was removed, 1 = a deprecated item was removed, 2 = usage error or a file that cannot
be read or parsed (fail closed: the caller decides what "the base file did not exist" means, this script never guesses).

Identity of an item (what "still exists" means). A renamed or moved item counts as removed.
  operation  = path plus HTTP method, for example "GET /v1/me".
  parameter  = the operation plus where it is sent (`in`) plus its name. Parameters shared at path level count for each
               operation of that path; a parameter given as a $ref is identified by what it resolves to.
  property   = the JSON pointer of the schema's `properties` map plus the property name, for example
               "#/components/schemas/Me/properties" and "email". Inline schemas inside operations are covered, because the
               pointer is the item's location in the contract. A schema that is renamed or moved loses its properties.
An item is deprecated when it is marked `deprecated: true` itself, or (properties and parameters) when the $ref it points to
resolves to something marked `deprecated: true`. Only local references ("#/...") are followed, including a path item that is a $ref.
Property identity is a JSON pointer, so a deprecated property inside allOf/oneOf is identified by its list index; the contract has none today,
and reordering such a list would read as a removal (fail closed).

Standard library plus pyyaml (already one of the hashed CI tools).
"""
import sys

try:
    import yaml
except ImportError:  # fail closed: without a parser nothing can be compared
    print("check_deprecated_removals: pyyaml is required (the hashed CI tools include it)")
    sys.exit(2)

METHODS = ("get", "put", "post", "delete", "options", "head", "patch", "trace")
MAX_REF_HOPS = 16
LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def _unescape(token):
    return token.replace("~1", "/").replace("~0", "~")


def _escape(token):
    return token.replace("~", "~0").replace("/", "~1")


def resolve(doc, node):
    """Follow local $ref chains. An unresolvable reference is returned as it is (it identifies nothing)."""
    hops = 0
    while isinstance(node, dict) and isinstance(node.get("$ref"), str) and node["$ref"].startswith("#/") and hops < MAX_REF_HOPS:
        target = doc
        for token in node["$ref"][2:].split("/"):
            token = _unescape(token)
            if isinstance(target, dict) and token in target:
                target = target[token]
            else:
                return node
        node = target
        hops += 1
    return node


def is_deprecated(doc, node):
    resolved = resolve(doc, node)
    return isinstance(resolved, dict) and (resolved.get("deprecated") is True or (isinstance(node, dict) and node.get("deprecated") is True))


def operations(doc):
    """Yield (path, METHOD, path item, operation) for every operation."""
    for path, raw in (doc.get("paths") or {}).items():
        item = resolve(doc, raw)  # a path item may be a local $ref
        if not isinstance(item, dict):
            continue
        for method in METHODS:
            op = item.get(method)
            if isinstance(op, dict):
                yield path, method.upper(), item, op


def parameters(doc, item, op):
    """{(in, name): deprecated} for one operation: path-level parameters first, the operation's own override them."""
    found = {}
    for source in (item.get("parameters"), op.get("parameters")):
        for raw in source or []:
            param = resolve(doc, raw)
            if isinstance(param, dict) and isinstance(param.get("name"), str) and isinstance(param.get("in"), str):
                found[(param["in"], param["name"])] = is_deprecated(doc, raw)
    return found


def property_maps(doc):
    """{JSON pointer of a `properties` map: that map}, found anywhere in the contract."""
    maps = {}

    def walk(node, pointer, is_properties_map):
        if isinstance(node, dict):
            if is_properties_map:
                maps[pointer] = node
                for name, spec in node.items():
                    walk(spec, f"{pointer}/{_escape(str(name))}", False)
                return
            for key, value in node.items():
                walk(value, f"{pointer}/{_escape(str(key))}", key == "properties" and isinstance(value, dict))
        elif isinstance(node, list):
            for index, value in enumerate(node):
                walk(value, f"{pointer}/{index}", False)

    walk(doc, "#", False)
    return maps


def check(base, head):
    """Return one message per deprecated item of the base contract that is missing from the head contract."""
    problems = []
    head_ops = {(path, method): (item, op) for path, method, item, op in operations(head)}

    for path, method, item, op in operations(base):
        if is_deprecated(base, op) and (path, method) not in head_ops:
            problems.append(f"operation {method} {path} is deprecated in the base contract and missing from the head contract")
        for (where, name), deprecated in parameters(base, item, op).items():
            if not deprecated:
                continue
            present = (path, method) in head_ops and (where, name) in parameters(head, *head_ops[(path, method)])
            if not present:
                problems.append(f"parameter {where} {name} of {method} {path} is deprecated in the base contract and missing from the head contract")

    head_maps = property_maps(head)
    for pointer, props in property_maps(base).items():
        for name, spec in props.items():
            if is_deprecated(base, spec) and name not in head_maps.get(pointer, {}):
                problems.append(f"property {name} of {pointer} is deprecated in the base contract and missing from the head contract")
    return problems


def load(path):
    """Return (document, None) or (None, message). A file that cannot be read or parsed is never treated as empty."""
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        return None, f"check_deprecated_removals: cannot read {path}: {exc}"
    try:
        document = yaml.load(text, Loader=LOADER)
    except yaml.YAMLError as exc:
        return None, f"check_deprecated_removals: cannot parse {path}: {str(exc).splitlines()[0] if str(exc) else 'invalid YAML'}"
    if not isinstance(document, dict) or "paths" not in document:
        return None, f"check_deprecated_removals: {path} is not an OpenAPI document (no paths)"
    return document, None


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    base, error = load(argv[1])
    if error:
        print(error)
        return 2
    head, error = load(argv[2])
    if error:
        print(error)
        return 2
    problems = check(base, head)
    for line in problems:
        print(line)
    if problems:
        print(f"{len(problems)} deprecated item(s) removed. v1 is additive only: deprecating is allowed, removing never.")
        return 1
    print("no deprecated item was removed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
