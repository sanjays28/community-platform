"""Tests for tools/ci/check_workspace_scripts.py (W1-S0-02). Standard library only."""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_workspace_scripts as cw  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def make_workspace(web_scripts, pkg_scripts):
    root = tempfile.mkdtemp()
    open(os.path.join(root, "pnpm-workspace.yaml"), "w").write("packages:\n  - web\n  - packages/*\n")
    for rel, name, scripts in [("web", "@platform/web", web_scripts), ("packages/ui", "@platform/ui", pkg_scripts)]:
        os.makedirs(os.path.join(root, rel), exist_ok=True)
        json.dump({"name": name, "scripts": scripts}, open(os.path.join(root, rel, "package.json"), "w"))
    return root


GOOD_WEB = {"lint": "x", "typecheck": "x", "test": "x", "build": "x"}


class WorkspaceScriptTests(unittest.TestCase):
    def test_w1_s0_02_complete_workspace_passes(self):
        self.assertEqual(cw.check(make_workspace(GOOD_WEB, {"typecheck": "tsc"})), [])

    def test_w1_s0_02_package_without_typecheck_fails(self):
        problems = cw.check(make_workspace(GOOD_WEB, {}))
        self.assertTrue(any("@platform/ui" in p and "typecheck" in p for p in problems))

    def test_w1_s0_02_web_without_build_fails(self):
        web = dict(GOOD_WEB)
        del web["build"]
        problems = cw.check(make_workspace(web, {"typecheck": "tsc"}))
        self.assertTrue(any("build" in p for p in problems))

    def test_w1_s0_02_web_without_test_or_lint_fails(self):
        problems = cw.check(make_workspace({"typecheck": "x", "build": "x"}, {"typecheck": "tsc"}))
        self.assertTrue(any("lint" in p for p in problems) and any("test" in p for p in problems))

    def test_w1_s0_02_missing_workspace_file_fails(self):
        self.assertTrue(cw.check(tempfile.mkdtemp()))

    def test_w1_s0_02_real_repository_passes(self):
        self.assertEqual(cw.check(REPO), [])


if __name__ == "__main__":
    unittest.main()
