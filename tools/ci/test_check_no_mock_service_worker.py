"""Tests for tools/ci/check_no_mock_service_worker.py (W1-S0-04). Standard library only. Temporary folders are left in place."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_no_mock_service_worker as guard  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def tree(files):
    root = tempfile.mkdtemp(prefix="w1-s0-04-msw-guard-")
    for rel, text in files.items():
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    return root


def run(root):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = guard.main(["check_no_mock_service_worker.py", root])
    return code, buffer.getvalue()


class GuardTests(unittest.TestCase):
    def test_w1_s0_04_a_clean_tree_passes(self):
        code, _ = run(tree({"web/public/robots.txt": "x", "web/app/page.tsx": "x"}))
        self.assertEqual(code, 0)

    def test_w1_s0_04_mock_service_worker_in_web_public_fails(self):
        code, output = run(tree({"web/public/mockServiceWorker.js": "x"}))
        self.assertEqual(code, 1)
        self.assertIn("web/public/mockServiceWorker.js", output)

    def test_w1_s0_04_a_public_folder_at_any_depth_fails(self):
        code, _ = run(tree({"mobile/guard/app/public/assets/mockServiceWorker.js": "x"}))
        self.assertEqual(code, 1)

    def test_w1_s0_04_a_root_public_folder_fails(self):
        code, _ = run(tree({"public/mockServiceWorker.js": "x"}))
        self.assertEqual(code, 1)

    def test_w1_s0_04_any_mock_service_worker_file_name_fails_ignoring_case(self):
        for name in ("mockServiceWorker.js.map", "MockServiceWorker.js", "mockserviceworker.mjs"):
            code, _ = run(tree({f"web/public/{name}": "x"}))
            self.assertEqual(code, 1, name)

    def test_w1_s0_04_the_same_file_name_outside_a_public_folder_is_not_this_guards_business(self):
        code, _ = run(tree({"packages/api-mocks/src/mockServiceWorker.ts": "x"}))
        self.assertEqual(code, 0)

    def test_w1_s0_04_node_modules_is_skipped_the_msw_package_ships_the_file_there(self):
        code, _ = run(tree({"node_modules/msw/lib/mockServiceWorker.js": "x", "web/node_modules/msw/public/mockServiceWorker.js": "x"}))
        self.assertEqual(code, 0)

    def test_w1_s0_04_msw_init_registration_in_a_package_json_fails(self):
        manifest = json.dumps({"name": "web", "msw": {"workerDirectory": ["public"]}})
        code, output = run(tree({"web/package.json": manifest}))
        self.assertEqual(code, 1)
        self.assertIn("workerDirectory", output)

    def test_w1_s0_04_a_package_json_without_it_passes(self):
        code, _ = run(tree({"web/package.json": json.dumps({"name": "web", "dependencies": {"msw": "3.0.4"}})}))
        self.assertEqual(code, 0)

    def test_w1_s0_04_a_missing_root_fails_closed(self):
        code, output = run(os.path.join(tempfile.mkdtemp(), "nowhere"))
        self.assertEqual(code, 2)
        self.assertIn("not a folder", output)

    def test_w1_s0_04_the_real_repository_has_no_mock_service_worker(self):
        code, output = run(REPO)
        self.assertEqual(code, 0, output)


if __name__ == "__main__":
    unittest.main()
