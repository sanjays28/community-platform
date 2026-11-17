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
    with open(os.path.join(root, "pnpm-workspace.yaml"), "w") as fh:
        fh.write("packages:\n  - web\n  - packages/*\n")
    for rel, name, scripts in [("web", "@platform/web", web_scripts), ("packages/ui", "@platform/ui", pkg_scripts)]:
        os.makedirs(os.path.join(root, rel), exist_ok=True)
        with open(os.path.join(root, rel, "package.json"), "w") as fh:
            json.dump({"name": name, "scripts": scripts}, fh)
    return root


GOOD_WEB = {"lint": "x", "typecheck": "x", "test": "x", "build": "x"}


class WorkspaceScriptTests(unittest.TestCase):
    def test_w1_s0_06_config_package_without_test_or_tokens_script_fails(self):
        root = make_workspace(GOOD_WEB, {"typecheck": "tsc"})
        os.makedirs(os.path.join(root, "packages", "config"))
        with open(os.path.join(root, "packages", "config", "package.json"), "w") as fh:
            json.dump({"name": "@platform/config", "scripts": {"typecheck": "tsc"}}, fh)
        problems = cw.check(root)
        self.assertTrue(any("@platform/config" in p and "test" in p for p in problems))
        self.assertTrue(any("@platform/config" in p and "tokens" in p for p in problems))

    def test_w1_s0_06_config_package_with_all_scripts_passes(self):
        root = make_workspace(GOOD_WEB, {"typecheck": "tsc"})
        os.makedirs(os.path.join(root, "packages", "config"))
        with open(os.path.join(root, "packages", "config", "package.json"), "w") as fh:
            json.dump({"name": "@platform/config", "scripts": {"typecheck": "x", "test": "x", "tokens": "x"}}, fh)
        self.assertEqual(cw.check(root), [])


    def test_w1_s0_04_generated_client_and_mock_packages_need_generate_and_test_scripts(self):
        for name, folder in (("@platform/api-client", "api-client"), ("@platform/api-mocks", "api-mocks")):
            root = make_workspace(GOOD_WEB, {"typecheck": "tsc"})
            os.makedirs(os.path.join(root, "packages", folder))
            with open(os.path.join(root, "packages", folder, "package.json"), "w") as fh:
                json.dump({"name": name, "scripts": {"typecheck": "tsc"}}, fh)
            problems = cw.check(root)
            self.assertTrue(any(name in p and "generate" in p for p in problems), name)
            self.assertTrue(any(name in p and "test" in p for p in problems), name)

    def test_w1_s0_04_generated_client_and_mock_packages_with_all_scripts_pass(self):
        root = make_workspace(GOOD_WEB, {"typecheck": "tsc"})
        for name, folder in (("@platform/api-client", "api-client"), ("@platform/api-mocks", "api-mocks")):
            os.makedirs(os.path.join(root, "packages", folder))
            with open(os.path.join(root, "packages", folder, "package.json"), "w") as fh:
                json.dump({"name": name, "scripts": {"typecheck": "x", "generate": "x", "test": "x", "seed-demo": "x"}}, fh)
        self.assertEqual(cw.check(root), [])

    def test_w1_s0_05_the_mock_package_needs_the_seed_demo_script_that_ci_re_runs(self):
        root = make_workspace(GOOD_WEB, {"typecheck": "tsc"})
        os.makedirs(os.path.join(root, "packages", "api-mocks"))
        with open(os.path.join(root, "packages", "api-mocks", "package.json"), "w") as fh:
            json.dump({"name": "@platform/api-mocks", "scripts": {"typecheck": "x", "generate": "x", "test": "x"}}, fh)
        problems = cw.check(root)
        self.assertTrue(any("@platform/api-mocks" in p and "seed-demo" in p for p in problems))

    def test_w1_s0_05_the_real_repository_defines_seed_demo(self):
        with open(os.path.join(REPO, "packages", "api-mocks", "package.json"), encoding="utf-8") as fh:
            self.assertIn("seed-demo", json.load(fh)["scripts"])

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

    def test_w1_s0_02_workspace_without_web_fails(self):
        root = tempfile.mkdtemp()
        with open(os.path.join(root, "pnpm-workspace.yaml"), "w") as fh:
            fh.write("packages:\n  - packages/*\n")
        os.makedirs(os.path.join(root, "packages", "ui"))
        with open(os.path.join(root, "packages", "ui", "package.json"), "w") as fh:
            json.dump({"name": "@platform/ui", "scripts": {"typecheck": "tsc"}}, fh)
        problems = cw.check(root)
        self.assertTrue(any("@platform/web" in p for p in problems))

    def test_w1_s0_02_unsupported_workspace_patterns_fail_closed(self):
        for pattern in ("!web", "apps/**"):
            root = make_workspace(GOOD_WEB, {"typecheck": "tsc"})
            with open(os.path.join(root, "pnpm-workspace.yaml"), "a") as fh:
                fh.write(f"  - '{pattern}'\n")
            problems = cw.check(root)
            self.assertTrue(any("unsupported" in p for p in problems), pattern)

    def test_w1_s0_02_quoted_and_commented_workspace_entries_are_read(self):
        root = make_workspace(GOOD_WEB, {"typecheck": "tsc"})
        with open(os.path.join(root, "pnpm-workspace.yaml"), "w") as fh:
            fh.write("# comment\npackages:\n  - 'web'   # the app\n  - \"packages/*\"\n")
        self.assertEqual(cw.check(root), [])

    def test_w1_s0_02_real_repository_passes(self):
        self.assertEqual(cw.check(REPO), [])


if __name__ == "__main__":
    unittest.main()
