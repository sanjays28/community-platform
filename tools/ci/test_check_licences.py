"""Tests for tools/ci/check_licences.py (W1-S0-02). Standard library only. Run: python3 -m unittest discover -s tools/ci."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_licences as cl  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ALLOW_TEXT = "\n".join(
    [
        "# kind | license | packages (blank = any) | reason",
        "allow | MIT | | permissive",
        "allow | Apache-2.0 | | permissive",
        "allow | MPL-2.0 | certifi,axe-core | reviewed, unmodified",
        "exception | LGPL-3.0-or-later | @img/sharp-libvips-* | founder approval 16 Nov 2026",
    ]
)


def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def rules():
    return cl.parse_allow(ALLOW_TEXT.splitlines())


def py(name, lic):
    return {"Name": name, "Version": "1.0", "License": lic}


def js(**by_license):
    return {lic: [{"name": n, "versions": ["1.0"]} for n in names] for lic, names in by_license.items()}


class LicenceCheckTests(unittest.TestCase):
    def test_w1_s0_02_allowed_licence_passes(self):
        self.assertEqual(cl.check([py("a", "MIT")], {}, rules()), [])

    def test_w1_s0_02_gpl_fails(self):
        bad = cl.check([py("a", "GPL-3.0-only")], {}, rules())
        self.assertEqual(len(bad), 1)
        self.assertIn("a", bad[0])

    def test_w1_s0_02_unknown_or_empty_licence_fails(self):
        self.assertEqual(len(cl.check([py("a", "UNKNOWN")], {}, rules())), 1)
        self.assertEqual(len(cl.check([py("a", "")], {}, rules())), 1)

    def test_w1_s0_02_or_expression_needs_one_allowed_alternative(self):
        self.assertEqual(cl.check([py("a", "MIT OR GPL-3.0-only")], {}, rules()), [])
        self.assertEqual(len(cl.check([py("a", "GPL-3.0-only OR AGPL-3.0-only")], {}, rules())), 1)

    def test_w1_s0_02_and_expression_needs_every_part_allowed(self):
        self.assertEqual(cl.check([py("a", "MIT AND Apache-2.0")], {}, rules()), [])
        self.assertEqual(len(cl.check([py("a", "MIT AND GPL-3.0-only")], {}, rules())), 1)

    def test_w1_s0_02_package_scoped_allow_only_for_named_packages(self):
        self.assertEqual(cl.check([py("certifi", "MPL-2.0")], {}, rules()), [])
        self.assertEqual(len(cl.check([py("other", "MPL-2.0")], {}, rules())), 1)

    def test_w1_s0_02_named_exception_matches_platform_variants_only(self):
        ok = js(**{"LGPL-3.0-or-later": ["@img/sharp-libvips-linux-x64", "@img/sharp-libvips-darwin-arm64"]})
        self.assertEqual(cl.check([], ok, rules()), [])
        bad = js(**{"LGPL-3.0-or-later": ["some-other-lgpl-package"]})
        self.assertEqual(len(cl.check([], bad, rules())), 1)

    def test_w1_s0_02_nested_parentheses_are_read(self):
        self.assertEqual(cl.check([py("a", "(MIT OR GPL-3.0-only) AND Apache-2.0")], {}, rules()), [])
        self.assertEqual(len(cl.check([py("a", "(GPL-3.0-only OR AGPL-3.0-only) AND MIT")], {}, rules())), 1)

    def test_w1_s0_02_and_binds_tighter_than_or(self):
        self.assertEqual(cl.check([py("a", "GPL-3.0-only AND MIT OR Apache-2.0")], {}, rules()), [])
        self.assertEqual(len(cl.check([py("a", "GPL-3.0-only AND MIT OR AGPL-3.0-only")], {}, rules())), 1)

    def test_w1_s0_02_odd_forms_fail_closed(self):
        for lic in ("GPL-2.0-only WITH Classpath-exception-2.0", "MIT or Apache-2.0", "MIT License; BSD License", "SEE LICENSE IN LICENSE"):
            self.assertEqual(len(cl.check([py("a", lic)], {}, rules())), 1, lic)

    def test_w1_s0_02_python_names_are_normalised(self):
        self.assertEqual(cl.check([py("Axe_Core", "MPL-2.0")], {}, rules()), [])

    def test_w1_s0_02_allow_line_without_reason_is_rejected(self):
        with self.assertRaises(ValueError):
            cl.parse_allow(["allow | MIT | | "])
        with self.assertRaises(ValueError):
            cl.parse_allow(["allow | MIT"])

    def test_w1_s0_02_exception_needs_a_package(self):
        with self.assertRaises(ValueError):
            cl.parse_allow(["exception | LGPL-3.0-or-later | | no package named"])

    def test_w1_s0_02_empty_input_fails_instead_of_passing_silently(self):
        d = tempfile.mkdtemp()
        allow = os.path.join(d, "allow.txt")
        empty = os.path.join(d, "empty.json")
        write(allow, ALLOW_TEXT)
        write(empty, "[]")
        self.assertEqual(cl.main(["--allow", allow, "--python-json", empty]), 1)

    def test_w1_s0_02_cli_exit_codes(self):
        d = tempfile.mkdtemp()
        allow = os.path.join(d, "allow.txt")
        good = os.path.join(d, "good.json")
        bad = os.path.join(d, "bad.json")
        write(allow, ALLOW_TEXT)
        write(good, '[{"Name": "a", "Version": "1", "License": "MIT"}]')
        write(bad, '[{"Name": "a", "Version": "1", "License": "GPL-3.0-only"}]')
        self.assertEqual(cl.main(["--allow", allow, "--python-json", good]), 0)
        self.assertEqual(cl.main(["--allow", allow, "--python-json", bad]), 1)

    def test_w1_s0_02_real_allow_file_parses_and_covers_known_licences(self):
        with open(os.path.join(HERE, "licences-allow.txt"), encoding="utf-8") as fh:
            real = cl.parse_allow(fh.read().splitlines())
        known = [
            py("x", "MIT License"),
            py("x", "BSD License"),
            py("x", "BSD-3-Clause"),
            py("x", "Apache-2.0 OR BSD-2-Clause"),
            py("x", "PSF-2.0"),
            py("certifi", "Mozilla Public License 2.0 (MPL 2.0)"),
        ]
        self.assertEqual(cl.check(known, {}, real), [])
        self.assertEqual(len(cl.check([py("x", "GPL-3.0-only")], {}, real)), 1)
        self.assertEqual(len(cl.check([py("x", "AGPL-3.0-only")], {}, real)), 1)
        self.assertEqual(len(cl.check([], js(**{"LGPL-3.0-or-later": ["unlisted-lgpl"]}), real)), 1)


if __name__ == "__main__":
    unittest.main()
