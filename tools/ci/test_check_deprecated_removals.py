"""Tests for tools/ci/check_deprecated_removals.py (W1-S0-04). Needs pyyaml (the hashed CI tools).

Rule under test: anything marked deprecated: true in the BASE contract must still exist in the HEAD contract.
"""
import copy
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_deprecated_removals as cdr  # noqa: E402


def doc():
    """A small contract with one of each kind of item, none deprecated."""
    return {
        "openapi": "3.0.3",
        "paths": {
            "/v1/things": {
                "parameters": [{"name": "tenant", "in": "header", "schema": {"type": "string"}}],
                "get": {
                    "operationId": "list_things",
                    "parameters": [
                        {"name": "limit", "in": "query", "schema": {"type": "integer"}},
                        {"$ref": "#/components/parameters/Cursor"},
                    ],
                    "responses": {"200": {"description": "ok", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Thing"}}}}},
                },
                "post": {"operationId": "create_thing", "responses": {"201": {"description": "created"}}},
            },
            "/v1/other": {"get": {"operationId": "get_other", "responses": {"200": {"description": "ok"}}}},
        },
        "components": {
            "parameters": {"Cursor": {"name": "cursor", "in": "query", "schema": {"type": "string"}}},
            "schemas": {
                "Thing": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "string"},
                        "legacy": {"type": "string"},
                        "child": {"$ref": "#/components/schemas/Child"},
                        "inline": {"type": "object", "properties": {"deep": {"type": "string"}}},
                    },
                },
                "Child": {"type": "object", "properties": {"name": {"type": "string"}}},
                "Marked": {"type": "string", "deprecated": True},
            },
        },
    }


def deprecated(d, mutate):
    out = copy.deepcopy(d)
    mutate(out)
    return out


class RuleTests(unittest.TestCase):
    def violations(self, base, head):
        return cdr.check(base, head)

    # operations
    def test_w1_s0_04_deprecated_operation_removed_fails(self):
        base = deprecated(doc(), lambda d: d["paths"]["/v1/other"]["get"].update(deprecated=True))
        head = copy.deepcopy(base)
        del head["paths"]["/v1/other"]
        out = self.violations(base, head)
        self.assertEqual(len(out), 1)
        self.assertIn("operation GET /v1/other", out[0])

    def test_w1_s0_04_deprecated_operation_kept_passes(self):
        base = deprecated(doc(), lambda d: d["paths"]["/v1/other"]["get"].update(deprecated=True))
        self.assertEqual(self.violations(base, copy.deepcopy(base)), [])

    def test_w1_s0_04_deprecated_operation_moved_to_another_path_counts_as_removed(self):
        base = deprecated(doc(), lambda d: d["paths"]["/v1/other"]["get"].update(deprecated=True))
        head = copy.deepcopy(base)
        head["paths"]["/v1/renamed"] = head["paths"].pop("/v1/other")
        self.assertEqual(len(self.violations(base, head)), 1)

    def test_w1_s0_04_deprecated_operation_moved_to_another_method_counts_as_removed(self):
        base = deprecated(doc(), lambda d: d["paths"]["/v1/things"]["post"].update(deprecated=True))
        head = copy.deepcopy(base)
        head["paths"]["/v1/things"]["put"] = head["paths"]["/v1/things"].pop("post")
        self.assertEqual(len(self.violations(base, head)), 1)

    def test_w1_s0_04_operation_behind_a_path_item_ref_is_still_protected(self):
        base = doc()
        base["components"]["pathItems"] = {"Other": {"get": {"operationId": "get_other", "deprecated": True, "responses": {"200": {"description": "ok"}}}}}
        base["paths"]["/v1/other"] = {"$ref": "#/components/pathItems/Other"}
        head = copy.deepcopy(base)
        del head["paths"]["/v1/other"]
        out = self.violations(base, head)
        self.assertEqual(len(out), 1)
        self.assertIn("operation GET /v1/other", out[0])

    def test_w1_s0_04_removing_an_operation_that_was_not_deprecated_is_left_to_oasdiff(self):
        base = doc()
        head = copy.deepcopy(base)
        del head["paths"]["/v1/other"]
        self.assertEqual(self.violations(base, head), [])

    def test_w1_s0_04_deprecating_without_removing_passes(self):
        base = doc()
        head = deprecated(base, lambda d: d["paths"]["/v1/other"]["get"].update(deprecated=True))
        self.assertEqual(self.violations(base, head), [])

    # parameters
    def test_w1_s0_04_deprecated_parameter_removed_fails(self):
        base = deprecated(doc(), lambda d: d["paths"]["/v1/things"]["get"]["parameters"][0].update(deprecated=True))
        head = copy.deepcopy(base)
        head["paths"]["/v1/things"]["get"]["parameters"].pop(0)
        out = self.violations(base, head)
        self.assertEqual(len(out), 1)
        self.assertIn("parameter query limit of GET /v1/things", out[0])

    def test_w1_s0_04_deprecated_parameter_kept_passes(self):
        base = deprecated(doc(), lambda d: d["paths"]["/v1/things"]["get"]["parameters"][0].update(deprecated=True))
        self.assertEqual(self.violations(base, copy.deepcopy(base)), [])

    def test_w1_s0_04_deprecated_parameter_reached_through_ref_removed_fails(self):
        base = deprecated(doc(), lambda d: d["components"]["parameters"]["Cursor"].update(deprecated=True))
        head = copy.deepcopy(base)
        head["paths"]["/v1/things"]["get"]["parameters"].pop(1)  # drops the $ref to Cursor
        out = self.violations(base, head)
        self.assertEqual(len(out), 1)
        self.assertIn("query cursor", out[0])

    def test_w1_s0_04_deprecated_path_level_parameter_removed_fails_for_each_operation(self):
        base = deprecated(doc(), lambda d: d["paths"]["/v1/things"]["parameters"][0].update(deprecated=True))
        head = copy.deepcopy(base)
        head["paths"]["/v1/things"]["parameters"].pop(0)
        out = self.violations(base, head)
        self.assertEqual(len(out), 2)  # GET and POST both lose it
        self.assertTrue(all("header tenant" in line for line in out))

    def test_w1_s0_04_parameter_identity_includes_where_it_is_sent(self):
        base = deprecated(doc(), lambda d: d["paths"]["/v1/things"]["get"]["parameters"][0].update(deprecated=True))
        head = copy.deepcopy(base)
        head["paths"]["/v1/things"]["get"]["parameters"][0]["in"] = "header"  # same name, different place: a different parameter
        self.assertEqual(len(self.violations(base, head)), 1)

    def test_w1_s0_04_removing_a_parameter_that_was_not_deprecated_is_left_to_oasdiff(self):
        base = doc()
        head = copy.deepcopy(base)
        head["paths"]["/v1/things"]["get"]["parameters"].pop(0)
        self.assertEqual(self.violations(base, head), [])

    # properties
    def test_w1_s0_04_deprecated_property_removed_fails(self):
        base = deprecated(doc(), lambda d: d["components"]["schemas"]["Thing"]["properties"]["legacy"].update(deprecated=True))
        head = copy.deepcopy(base)
        del head["components"]["schemas"]["Thing"]["properties"]["legacy"]
        out = self.violations(base, head)
        self.assertEqual(len(out), 1)
        self.assertIn("property legacy of #/components/schemas/Thing/properties", out[0])

    def test_w1_s0_04_deprecated_property_kept_passes(self):
        base = deprecated(doc(), lambda d: d["components"]["schemas"]["Thing"]["properties"]["legacy"].update(deprecated=True))
        self.assertEqual(self.violations(base, copy.deepcopy(base)), [])

    def test_w1_s0_04_deprecated_inline_nested_property_removed_fails(self):
        base = deprecated(doc(), lambda d: d["components"]["schemas"]["Thing"]["properties"]["inline"]["properties"]["deep"].update(deprecated=True))
        head = copy.deepcopy(base)
        del head["components"]["schemas"]["Thing"]["properties"]["inline"]["properties"]["deep"]
        self.assertEqual(len(self.violations(base, head)), 1)

    def test_w1_s0_04_property_deprecated_through_a_ref_removed_fails(self):
        base = deprecated(doc(), lambda d: d["components"]["schemas"]["Child"].update(deprecated=True))
        head = copy.deepcopy(base)
        del head["components"]["schemas"]["Thing"]["properties"]["child"]
        out = self.violations(base, head)
        self.assertEqual(len(out), 1)
        self.assertIn("property child", out[0])

    def test_w1_s0_04_deprecated_property_in_a_renamed_schema_counts_as_removed(self):
        base = deprecated(doc(), lambda d: d["components"]["schemas"]["Child"]["properties"]["name"].update(deprecated=True))
        head = copy.deepcopy(base)
        head["components"]["schemas"]["ChildRenamed"] = head["components"]["schemas"].pop("Child")
        self.assertGreaterEqual(len(self.violations(base, head)), 1)

    def test_w1_s0_04_property_named_properties_is_a_normal_property(self):
        base = doc()
        base["components"]["schemas"]["Thing"]["properties"]["properties"] = {"type": "string", "deprecated": True}
        head = copy.deepcopy(base)
        del head["components"]["schemas"]["Thing"]["properties"]["properties"]
        out = self.violations(base, head)
        self.assertEqual(len(out), 1)
        self.assertIn("property properties", out[0])

    def test_w1_s0_04_removing_a_property_that_was_not_deprecated_is_left_to_oasdiff(self):
        base = doc()
        head = copy.deepcopy(base)
        del head["components"]["schemas"]["Thing"]["properties"]["legacy"]
        self.assertEqual(self.violations(base, head), [])

    def test_w1_s0_04_identical_contracts_pass(self):
        self.assertEqual(self.violations(doc(), doc()), [])

    def test_w1_s0_04_unresolvable_ref_in_base_does_not_hide_a_removal(self):
        base = deprecated(doc(), lambda d: d["paths"]["/v1/other"]["get"].update(deprecated=True, parameters=[{"$ref": "#/components/parameters/Missing"}]))
        head = copy.deepcopy(base)
        del head["paths"]["/v1/other"]
        out = self.violations(base, head)
        self.assertTrue(any("operation GET /v1/other" in line for line in out))


class FileTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="w1-s0-04-deprecated-")  # left in place, nothing is deleted

    def write(self, name, document):
        path = os.path.join(self.dir, name)
        with open(path, "w", encoding="utf-8") as fh:
            yaml.safe_dump(document, fh)
        return path

    def run_main(self, base, head):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = cdr.main(["check_deprecated_removals.py", base, head])
        return code, buffer.getvalue()

    def test_w1_s0_04_main_returns_zero_when_nothing_is_removed(self):
        base = doc()
        path = self.write("a.yaml", base)
        code, _ = self.run_main(path, self.write("b.yaml", base))
        self.assertEqual(code, 0)

    def test_w1_s0_04_main_returns_one_and_names_the_item_when_a_deprecated_item_is_removed(self):
        base = deprecated(doc(), lambda d: d["paths"]["/v1/other"]["get"].update(deprecated=True))
        head = copy.deepcopy(base)
        del head["paths"]["/v1/other"]
        code, output = self.run_main(self.write("a.yaml", base), self.write("b.yaml", head))
        self.assertEqual(code, 1)
        self.assertIn("GET /v1/other", output)

    def test_w1_s0_04_unreadable_base_fails_closed(self):
        code, output = self.run_main(os.path.join(self.dir, "missing.yaml"), self.write("b.yaml", doc()))
        self.assertEqual(code, 2)
        self.assertIn("cannot read", output)

    def test_w1_s0_04_unreadable_head_fails_closed(self):
        code, output = self.run_main(self.write("a.yaml", doc()), os.path.join(self.dir, "missing.yaml"))
        self.assertEqual(code, 2)
        self.assertIn("cannot read", output)

    def test_w1_s0_04_unparsable_file_fails_closed(self):
        broken = os.path.join(self.dir, "broken.yaml")
        with open(broken, "w", encoding="utf-8") as fh:
            fh.write("paths: [unclosed\n")
        code, output = self.run_main(broken, self.write("b.yaml", doc()))
        self.assertEqual(code, 2)
        self.assertIn("cannot parse", output)

    def test_w1_s0_04_a_file_that_is_not_a_contract_fails_closed(self):
        not_a_contract = self.write("list.yaml", ["a", "b"])
        code, output = self.run_main(not_a_contract, self.write("b.yaml", doc()))
        self.assertEqual(code, 2)
        self.assertIn("not an OpenAPI document", output)

    def test_w1_s0_04_wrong_number_of_arguments_is_a_usage_error(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = cdr.main(["check_deprecated_removals.py", "only-one"])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
