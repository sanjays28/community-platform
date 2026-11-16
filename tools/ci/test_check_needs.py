"""Tests for tools/ci/check_needs.py, the logic of the ci-gate job (W1-S0-02). Standard library only."""
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_needs as cn  # noqa: E402


def needs(**results):
    return json.dumps({name: {"result": result, "outputs": {}} for name, result in results.items()})


class GateTests(unittest.TestCase):
    def test_w1_s0_02_all_success_passes(self):
        self.assertEqual(cn.evaluate(needs(backend="success", web="success")), [])

    def test_w1_s0_02_failure_fails_the_gate(self):
        self.assertEqual(len(cn.evaluate(needs(backend="success", web="failure"))), 1)

    def test_w1_s0_02_skipped_counts_as_failure(self):
        self.assertEqual(len(cn.evaluate(needs(backend="success", web="skipped"))), 1)

    def test_w1_s0_02_cancelled_counts_as_failure(self):
        self.assertEqual(len(cn.evaluate(needs(backend="cancelled"))), 1)

    def test_w1_s0_02_gate_with_no_dependencies_fails(self):
        self.assertTrue(cn.evaluate("{}"))

    def test_w1_s0_02_unreadable_input_fails(self):
        self.assertTrue(cn.evaluate("not json"))
        self.assertTrue(cn.evaluate(""))

    def test_w1_s0_02_cli_exit_codes(self):
        with mock.patch.dict(os.environ, {"NEEDS_JSON": needs(a="success")}):
            self.assertEqual(cn.main(), 0)
        with mock.patch.dict(os.environ, {"NEEDS_JSON": needs(a="failure")}):
            self.assertEqual(cn.main(), 1)


if __name__ == "__main__":
    unittest.main()
