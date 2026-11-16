#!/usr/bin/env python3
"""Builds one-change copies of the real API contract for the breaking-change proof rows (W1-S0-04).

Usage: make_breaking_samples.py OUT_DIR [CONTRACT]   (default CONTRACT: docs/04-specs/api/openapi.yaml)
Writes OUT_DIR/base.yaml, one head file per scenario and OUT_DIR/samples.tsv with the columns
name, kind (fail or pass), oasdiff check id (or "-"), head file name. Needs pyyaml (the hashed CI tools).
Nothing in the repository is changed; the contract is only read.
"""
import copy
import datetime
import os
import sys

import yaml

LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
DUMPER = getattr(yaml, "CSafeDumper", yaml.SafeDumper)
PAST_SUNSET = "2020-01-01"  # a deprecation whose sunset date has passed: removal is then "sanctioned" by oasdiff
FUTURE_SUNSET = (datetime.date.today() + datetime.timedelta(days=400)).isoformat()
SESSIONS = "/v1/me/sessions"  # a path with one GET and the limit and cursor query parameters
ME = "/v1/me"


def load(path):
    with open(path, encoding="utf-8") as fh:
        return yaml.load(fh, Loader=LOADER)


def schemas(doc):
    return doc["components"]["schemas"]


def request_schema_with_enum(doc):
    """The first request body schema that has a string property with an enum (found, not hard-coded)."""
    for item in doc["paths"].values():
        for method, op in item.items():
            if method not in ("post", "put", "patch"):
                continue
            ref = op.get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema", {}).get("$ref")
            if not ref:
                continue
            name = ref.rsplit("/", 1)[1]
            for prop, spec in schemas(doc)[name].get("properties", {}).items():
                if "enum" in spec and len(spec["enum"]) > 1:
                    return name, prop
    raise SystemExit("make_breaking_samples: no request property with an enum found")


def request_schema_with_optional_property(doc):
    for item in doc["paths"].values():
        for method, op in item.items():
            if method not in ("post", "put", "patch"):
                continue
            ref = op.get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema", {}).get("$ref")
            if not ref:
                continue
            name = ref.rsplit("/", 1)[1]
            sch = schemas(doc)[name]
            optional = [p for p in sch.get("properties", {}) if p not in sch.get("required", [])]
            if optional:
                return name, optional[0]
    raise SystemExit("make_breaking_samples: no request schema with an optional property found")


def deprecate(op_or_param):
    op_or_param["deprecated"] = True
    op_or_param["x-sunset"] = PAST_SUNSET


def build(base):
    """Returns a list of (name, kind, check_id, head_document). kind is 'fail' or 'pass'."""
    out = []

    def add(name, kind, check, mutate, prepare=None):
        """prepare changes a copy that becomes both the base and the starting point of the head."""
        b = copy.deepcopy(base)
        if prepare:
            prepare(b)
        h = copy.deepcopy(b)
        mutate(h)
        out.append((name, kind, check, b, h))

    req_enum_schema, req_enum_prop = request_schema_with_enum(base)
    opt_schema, opt_prop = request_schema_with_optional_property(base)

    # Pass cases: these must never be blocked.
    add("identical contract", "pass", "-", lambda h: None)
    add("added optional response field", "pass", "-", lambda h: schemas(h)["Me"]["properties"].update({"nickname": {"type": "string", "nullable": True}}))
    add("added endpoint", "pass", "-", lambda h: h["paths"].update({"/v1/me/extra": {"get": {**copy.deepcopy(h["paths"][ME]["get"]), "operationId": "get_me_extra"}}}))
    add("added optional request field", "pass", "-", lambda h: schemas(h)[opt_schema]["properties"].update({"proof_extra_optional": {"type": "string"}}))
    add("operation marked deprecated, not removed", "pass", "-", lambda h: (h["paths"][SESSIONS]["get"].update({"deprecated": True, "x-sunset": FUTURE_SUNSET})))

    # Already caught by oasdiff's default levels (control rows: they must keep failing).
    add("removed endpoint without deprecation", "fail", "api-removed-without-deprecation", lambda h: h["paths"][SESSIONS].pop("get"))
    add("removed required response field", "fail", "response-required-property-removed", lambda h: (schemas(h)["Me"]["properties"].pop("user_id"), schemas(h)["Me"]["required"].remove("user_id")))
    add("renamed required response field", "fail", "response-required-property-removed", lambda h: (schemas(h)["Me"]["properties"].update({"phone": schemas(h)["Me"]["properties"].pop("phone_e164")}), schemas(h)["Me"]["required"].__setitem__(schemas(h)["Me"]["required"].index("phone_e164"), "phone")))
    add("removed request parameter", "fail", "request-parameter-removed", lambda h: h["paths"][SESSIONS]["get"].update({"parameters": [p for p in h["paths"][SESSIONS]["get"]["parameters"] if p["name"] != "limit"]}))
    add("removed request property", "fail", "request-property-removed", lambda h: schemas(h)[opt_schema]["properties"].pop(opt_prop))
    add("added response enum value", "fail", "response-property-enum-value-added", lambda h: schemas(h)["Me"]["properties"]["session_state"]["enum"].append("proof_new_value"))
    add("added required request field", "fail", "new-required-request-property", lambda h: (schemas(h)[opt_schema]["properties"].update({"proof_extra_required": {"type": "string"}}), schemas(h)[opt_schema].setdefault("required", []).append("proof_extra_required")))
    add("removed request enum value", "fail", "request-property-enum-value-removed", lambda h: schemas(h)[req_enum_schema]["properties"][req_enum_prop]["enum"].pop())

    # The removal-type checks that oasdiff reports at info level and that tools/ci/oasdiff-severity.txt raises to error.
    add("operation deprecated, then removed", "fail", "api-removed-with-deprecation",
        lambda h: h["paths"][SESSIONS].pop("get"),
        lambda b: deprecate(b["paths"][SESSIONS]["get"]))
    add("path deprecated, then removed", "fail", "api-path-removed-with-deprecation",
        lambda h: h["paths"].pop(SESSIONS),
        lambda b: deprecate(b["paths"][SESSIONS]["get"]))
    add("operationId removed", "fail", "api-operation-id-removed", lambda h: h["paths"][ME]["get"].pop("operationId"))
    add("schema removed", "fail", "api-schema-removed",
        lambda h: schemas(h).pop("ProofUnusedSchema"),
        lambda b: schemas(b).update({"ProofUnusedSchema": {"type": "object", "properties": {"a": {"type": "string"}}}}))
    add("request parameter deprecated, then removed", "fail", "request-parameter-removed-with-deprecation",
        lambda h: h["paths"][SESSIONS]["get"].update({"parameters": [p for p in h["paths"][SESSIONS]["get"]["parameters"] if p["name"] != "limit"]}),
        lambda b: [deprecate(p) for p in b["paths"][SESSIONS]["get"]["parameters"] if p["name"] == "limit"])
    add("request property deprecated, then removed", "fail", "request-property-removed-with-deprecation",
        lambda h: schemas(h)[opt_schema]["properties"].pop(opt_prop),
        lambda b: deprecate(schemas(b)[opt_schema]["properties"][opt_prop]))
    add("optional response property removed", "fail", "response-optional-property-removed", lambda h: schemas(h)["Me"]["properties"].pop("email"))
    add("optional write-only response property removed", "fail", "response-optional-write-only-property-removed",
        lambda h: schemas(h)["Me"]["properties"].pop("proof_write_only_optional"),
        lambda b: schemas(b)["Me"]["properties"].update({"proof_write_only_optional": {"type": "string", "writeOnly": True}}))

    def add_required_write_only(b):
        schemas(b)["Me"]["properties"]["proof_write_only_required"] = {"type": "string", "writeOnly": True}
        schemas(b)["Me"]["required"].append("proof_write_only_required")

    add("required write-only response property removed", "fail", "response-required-write-only-property-removed",
        lambda h: (schemas(h)["Me"]["properties"].pop("proof_write_only_required"), schemas(h)["Me"]["required"].remove("proof_write_only_required")),
        add_required_write_only)
    add("required response property deprecated, then removed", "fail", "response-required-property-removed-with-deprecation",
        lambda h: (schemas(h)["Me"]["properties"].pop("phone_e164"), schemas(h)["Me"]["required"].remove("phone_e164")),
        lambda b: deprecate(schemas(b)["Me"]["properties"]["phone_e164"]))
    add("response enum value removed", "fail", "response-property-enum-value-removed", lambda h: schemas(h)["Me"]["properties"]["session_state"]["enum"].pop())
    add("optional response header removed", "fail", "optional-response-header-removed",
        lambda h: h["paths"][ME]["get"]["responses"]["200"].pop("headers"),
        lambda b: b["paths"][ME]["get"]["responses"]["200"].update({"headers": {"X-Proof-Header": {"schema": {"type": "string"}}}}))
    add("documented error response removed", "fail", "response-non-success-status-removed", lambda h: h["paths"][ME]["get"]["responses"].pop("429"))
    return out


def main(argv):
    if len(argv) < 2 or argv[1].startswith("--"):
        print(__doc__)
        return 2
    out_dir = argv[1]
    contract = argv[2] if len(argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "04-specs", "api", "openapi.yaml")
    os.makedirs(out_dir, exist_ok=True)
    base = load(contract)
    rows = []
    wrote_base = False
    for index, (name, kind, check, b, h) in enumerate(build(base), 1):
        base_name = f"{index:02d}-base.yaml"
        head_name = f"{index:02d}-head.yaml"
        for file_name, doc in ((base_name, b), (head_name, h)):
            with open(os.path.join(out_dir, file_name), "w", encoding="utf-8") as fh:
                yaml.dump(doc, fh, Dumper=DUMPER, sort_keys=False, width=1000, allow_unicode=True)
        rows.append((name, kind, check, base_name, head_name))
        wrote_base = True
    with open(os.path.join(out_dir, "samples.tsv"), "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write("\t".join(row) + "\n")
    print(f"wrote {len(rows)} samples to {out_dir}" if wrote_base else "no samples")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
