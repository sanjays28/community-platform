"""Tests for tools/ci/check_redocly_zero.py (W1-S0-02). Standard library only."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_redocly_zero as cr  # noqa: E402


def out(errors, warnings):
    return 'noise before\n{"totals": {"errors": %d, "warnings": %d, "ignored": 0}}\n' % (errors, warnings)


class RedoclyTests(unittest.TestCase):
    def test_w1_s0_02_zero_errors_and_warnings_passes(self):
        self.assertEqual(cr.evaluate(out(0, 0)), [])

    def test_w1_s0_02_warning_fails(self):
        self.assertEqual(len(cr.evaluate(out(0, 1))), 1)

    def test_w1_s0_02_error_fails(self):
        self.assertEqual(len(cr.evaluate(out(2, 0))), 1)

    def test_w1_s0_02_missing_totals_or_bad_json_fails(self):
        self.assertTrue(cr.evaluate("{}"))
        self.assertTrue(cr.evaluate("no json at all"))
        self.assertTrue(cr.evaluate(""))


if __name__ == "__main__":
    unittest.main()
