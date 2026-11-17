"""Tests for tools/ci/check_fixtures_fiction.py (W1-S0-05). Standard library only. Temporary folders are left in place.

Bad samples are built at run time from parts, so no real-looking value is ever written in the repository.
"""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_fixtures_fiction as fic  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ALLOW = {"given_names": ["Asha", "Ravi"], "family_names": ["Rao", "Nair"]}


def tree(files, allow=True):
    root = tempfile.mkdtemp(prefix="w1-s0-05-fiction-")
    if allow:
        files = {"fiction-allowlist.json": ALLOW, **files}
    for name, data in files.items():
        path = os.path.join(root, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh) if not isinstance(data, str) else fh.write(data)
    return root


def envelope(items):
    return {"society_id": "00000000-0000-4000-8000-000000000001", "items": items}


def run(args):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = fic.main(["check_fixtures_fiction.py", *args])
    return code, buffer.getvalue()


def person(**changes):
    base = {"id": "00000000-0000-4000-8000-0000000000a1", "full_name": "Asha Rao", "phone_e164": "+91" + "0" + "000000001", "email": "asha.rao.1@example.invalid"}
    base.update(changes)
    return base


class FixtureTests(unittest.TestCase):
    def check(self, items, name="people.json"):
        return run([tree({name: envelope(items)})])

    def test_w1_s0_05_a_clean_fixture_passes(self):
        code, output = self.check([person()])
        self.assertEqual(code, 0, output)

    def test_w1_s0_05_a_real_form_mobile_number_fails(self):
        real_form = "+91" + "9" + "8450" + "12345"  # built from parts, never written whole
        for value in (real_form, real_form.replace("+91", "+91 "), "9" + "8450" + "12345"):
            code, output = self.check([person(phone_e164=value)])
            self.assertEqual(code, 1, value)
            self.assertIn("phone", output)

    def test_w1_s0_05_a_phone_field_must_be_the_impossible_form_even_if_it_is_not_a_mobile_number(self):
        code, _ = self.check([person(phone_e164="+91" + "080" + "12345678")])
        self.assertEqual(code, 1)

    def test_w1_s0_05_an_email_must_be_on_the_reserved_domain(self):
        for value in ("a" + "@" + "gmail" + ".com", "a" + "@" + "example" + ".in", "a" + "@" + "example" + ".com"):
            code, output = self.check([person(email=value)])
            self.assertEqual(code, 1, value)
            self.assertIn("email", output)

    def test_w1_s0_05_a_long_digit_run_such_as_an_aadhaar_or_account_number_fails(self):
        for value in ("2345" + " " + "6789" + " " + "0123", "1234567890" + "12", "00" + "123456789" + "0123"):
            code, _ = self.check([person(full_name="Asha Rao", note="ref " + value)])
            self.assertEqual(code, 1, value)

    def test_w1_s0_05_the_marked_statement_reference_is_allowed(self):
        line = {"narration": "NEFT/000000" + "123456/A-101/ASHA RAO", "parsed": {"utr": "000000" + "123456"}}
        code, output = run([tree({"people.json": envelope([person()]), "statement-lines.json": envelope([line])})])
        self.assertEqual(code, 0, output)

    def test_w1_s0_05_a_bank_code_a_pan_and_a_gstin_must_be_the_impossible_forms(self):
        real_ifsc = "ABCD" + "0" + "123456"
        real_pan = "ABCDE" + "1234" + "F"
        real_gstin = "29" + real_pan + "1Z5"
        for key, value in (("ifsc", real_ifsc), ("pan", real_pan), ("gstin", real_gstin)):
            code, output = self.check([{"name": "Demo Vendor", key: value}], "vendors.json")
            self.assertEqual(code, 1, key)
            self.assertIn(key, output)
        ok = {"name": "Demo Vendor", "ifsc": "ZZZZ0" + "000001", "pan": "DEM" + "Z" + "E0001A", "gstin": "00" + "DEM" + "Z" + "E0001A1Z5"}
        code, output = self.check([ok], "vendors.json")
        self.assertEqual(code, 0, output)

    def test_w1_s0_05_a_web_address_outside_the_reserved_names_fails(self):
        for value in ("https://" + "bank" + ".com/pay", "see " + "society" + ".in", "www." + "example2" + ".org"):
            code, _ = self.check([{"title": value}], "notices.json")
            self.assertEqual(code, 1, value)

    def test_w1_s0_05_a_token_like_string_fails(self):
        code, output = self.check([{"title": "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"}], "notices.json")
        self.assertEqual(code, 1)
        self.assertIn("token", output)

    def test_w1_s0_05_a_uuid_is_not_a_token(self):
        code, output = self.check([{"id": "0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d", "title": "x"}], "notices.json")
        self.assertEqual(code, 0, output)

    def test_w1_s0_05_a_person_name_outside_the_committed_lists_fails(self):
        code, output = self.check([person(full_name="Asha Zzyzx")])
        self.assertEqual(code, 1)
        self.assertIn("name", output)

    def test_w1_s0_05_names_in_other_files_must_be_people_vendors_or_the_system(self):
        files = {
            "people.json": envelope([person()]),
            "tickets.json": envelope([{"raised_by_name": "Asha Rao", "assignee_name": "Stranger Nobody"}]),
        }
        code, output = run([tree(files)])
        self.assertEqual(code, 1)
        self.assertIn("Stranger Nobody", output)

    def test_w1_s0_05_the_system_and_the_gateway_are_allowed_names(self):
        files = {"people.json": envelope([person()]), "journal-entries.json": envelope([{"posted_by_name": "System"}, {"posted_by_name": "Payment gateway"}])}
        code, output = run([tree(files)])
        self.assertEqual(code, 0, output)

    def test_w1_s0_05_the_placeholder_for_an_unknown_payer_is_allowed_but_other_unknown_names_are_not(self):
        files = {"people.json": envelope([person()]), "statement-lines.json": envelope([{"parsed": {"payer_name": "UNKNOWN PAYER"}}])}
        code, output = run([tree(files)])
        self.assertEqual(code, 0, output)
        files["statement-lines.json"] = envelope([{"parsed": {"payer_name": "SOMEONE ELSE"}}])
        code, _ = run([tree(files)])
        self.assertEqual(code, 1)

    def test_w1_s0_05_a_missing_allow_list_fails_closed(self):
        code, output = run([tree({"people.json": envelope([person()])}, allow=False)])
        self.assertEqual(code, 2)
        self.assertIn("allowlist", output)

    def test_w1_s0_05_an_unparsable_json_file_fails_closed(self):
        code, output = run([tree({"units.json": "{ not json"})])
        self.assertEqual(code, 2)
        self.assertIn("cannot read", output)

    def test_w1_s0_05_a_file_without_the_society_envelope_fails(self):
        code, output = run([tree({"units.json": [{"id": "x"}]})])
        self.assertEqual(code, 1)
        self.assertIn("society_id", output)

    def test_w1_s0_05_a_missing_folder_fails_closed(self):
        code, _ = run([os.path.join(tempfile.mkdtemp(), "nowhere")])
        self.assertEqual(code, 2)

    # Review fixes (W1-S0-05): loopholes found by the security review, each with a bad sample built from parts.
    def test_w1_s0_05_review_a_bank_and_tax_id_in_lower_case_is_still_caught(self):
        for value in ("hdfc" + "0001234", "abcde" + "1234f", "29abcde" + "1234f1z5"):
            code, output = self.check([person(note=f"paid via {value}")])
            self.assertEqual(code, 1, value)

    def test_w1_s0_05_review_digit_runs_with_dots_slashes_or_non_ascii_digits_are_caught(self):
        for value in ("98765" + ".43210", "1234" + "." + "5678" + "." + "9012", "\uff19\uff18\uff17\uff16\uff15\uff14\uff13\uff12\uff11\uff10"):
            code, output = self.check([person(note=f"call {value}")])
            self.assertEqual(code, 1, value)

    def test_w1_s0_05_review2_money_text_with_decimals_is_not_a_digit_run(self):
        code, output = self.check([person(note="4350.00 1450.00 2000.00 3000.00")])
        self.assertEqual(code, 0, output)

    def test_w1_s0_05_review_more_domain_endings_are_caught(self):
        for value in ("shop" + ".ai", "mail" + ".me", "pay" + ".xyz", "t" + ".me/abc", "bit" + ".ly/abc"):
            code, output = self.check([person(note=f"see {value}")])
            self.assertEqual(code, 1, value)

    def test_w1_s0_05_review_a_payee_or_vendor_name_must_be_known(self):
        stranger = "Not" + " A Vendor"
        for key in ("vendor_name", "upi_payee_name"):
            code, output = self.check([{key: stranger}], name="expenses.json")
            self.assertEqual(code, 1, key)

    def test_w1_s0_05_review_a_name_inside_a_bank_narration_must_be_a_known_person(self):
        good = "NEFT/000000100000/A-102/ASHA RAO"
        code, output = run([tree({"people.json": envelope([person()]), "statement-lines.json": envelope([{"narration": good}])})])
        self.assertEqual(code, 0, output)
        bad = "NEFT/000000100000/A-102/" + "SOME STRANGER"
        code, output = run([tree({"people.json": envelope([person()]), "statement-lines.json": envelope([{"narration": bad}])})])
        self.assertEqual(code, 1, output)

    def test_w1_s0_05_review_a_pincode_must_be_the_impossible_000000(self):
        code, output = self.check([{"pincode": "56" + "0001"}], name="society.json")
        self.assertEqual(code, 1, output)

    def test_w1_s0_05_review_a_denied_public_figure_name_fails_even_if_it_is_on_the_lists(self):
        allow = {**ALLOW, "denied_names": ["Asha Rao"]}
        root = tree({"fiction-allowlist.json": allow, "people.json": envelope([person()])}, allow=False)
        code, output = run([root])
        self.assertEqual(code, 1, output)
        self.assertIn("denied", output)

    def test_w1_s0_05_review_the_committed_allow_list_carries_a_non_empty_deny_list_and_no_person_is_on_it(self):
        with open(os.path.join(REPO, "packages", "api-mocks", "fixtures", "fiction-allowlist.json"), encoding="utf-8") as fh:
            allow = json.load(fh)
        self.assertGreaterEqual(len(allow.get("denied_names", [])), 20)
        with open(os.path.join(REPO, "packages", "api-mocks", "fixtures", "sunrise-residency", "people.json"), encoding="utf-8") as fh:
            names = {p["full_name"] for p in json.load(fh)["items"]}
        self.assertEqual(names & set(allow["denied_names"]), set())


class SourceTests(unittest.TestCase):
    def source(self, text, name="x.ts"):
        root = tempfile.mkdtemp(prefix="w1-s0-05-source-")
        with open(os.path.join(root, name), "w", encoding="utf-8") as fh:
            fh.write(text)
        return run(["--source-dir", root])

    def test_w1_s0_05_clean_generator_source_passes(self):
        code, output = self.source("export const x = 1; // Math.random is not used here\n")
        self.assertEqual(code, 0, output)

    def test_w1_s0_05_the_clock_and_unseeded_random_sources_fail(self):
        for call in ("Math" + ".random()", "Date" + ".now()", "new " + "Date()", "performance" + ".now()", "crypto" + ".randomUUID()", "crypto" + ".getRandomValues(a)", "process" + ".hrtime()"):
            code, output = self.source(f"export const x = {call};\n")
            self.assertEqual(code, 1, call)
            self.assertIn("x.ts", output)

    def test_w1_s0_05_review_spaced_bracketed_and_aliased_clock_and_random_forms_fail(self):
        forms = (
            "Date" + " .now()", "Date" + "\n.now()", 'globalThis["Date"].now()', 'Math["random"]()', "new Intl" + ".DateTimeFormat()",
            'import { randomBytes } from "node:crypto";', 'const { randomUUID } = require("node:crypto");', "process" + '["hrtime"]()', "performance" + " .now()",
            "new Date" + "(0)", "Date" + "()", "x.toLocale" + "String()", "process" + ".env.TZ",
        )
        for form in forms:
            code, output = self.source(f"export const x = {form};\n")
            self.assertEqual(code, 1, form)

    def test_w1_s0_05_review2_a_comment_marker_inside_a_string_does_not_hide_a_call(self):
        for text in ('const u = "https://x"; const r = Math' + '.random();\n', 'const a = "/*"; const r = Math' + '.random(); const b = "*/";\n', "const a = `//`; const r = Date" + ".now();\n"):
            code, output = self.source(text)
            self.assertEqual(code, 1, text)

    def test_w1_s0_05_review2_destructuring_math_and_other_script_suffixes_are_covered(self):
        code, output = self.source("const { random } = Math" + ";\n")
        self.assertEqual(code, 1, output)
        for name in ("a.mts", "a.js", "a.mjs", "a.cts"):
            code, output = self.source("export const x = Date" + ".now();\n", name=name)
            self.assertEqual(code, 1, name)

    def test_w1_s0_05_review_the_hash_function_import_is_allowed_only_in_write_ts(self):
        code, output = self.source('import { createHash } from "node:crypto";\n', name="write.ts")
        self.assertEqual(code, 0, output)
        code, output = self.source('import { createHash } from "node:crypto";\n', name="other.ts")
        self.assertEqual(code, 1, output)

    def test_w1_s0_05_nested_files_are_scanned_too(self):
        root = tempfile.mkdtemp(prefix="w1-s0-05-source-")
        os.makedirs(os.path.join(root, "engine"))
        with open(os.path.join(root, "engine", "deep.ts"), "w", encoding="utf-8") as fh:
            fh.write("export const t = " + "Date" + ".now();\n")
        code, output = run(["--source-dir", root])
        self.assertEqual(code, 1)
        self.assertIn("deep.ts", output)

    def test_w1_s0_05_a_missing_source_folder_fails_closed(self):
        code, _ = run(["--source-dir", os.path.join(tempfile.mkdtemp(), "nowhere")])
        self.assertEqual(code, 2)


class RealRepositoryTests(unittest.TestCase):
    def test_w1_s0_05_the_real_generator_source_is_clean(self):
        code, output = run(["--source-dir", os.path.join(REPO, "packages", "api-mocks", "seed")])
        self.assertEqual(code, 0, output)


if __name__ == "__main__":
    unittest.main()
