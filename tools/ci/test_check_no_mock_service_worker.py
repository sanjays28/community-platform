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
        code, _ = run(tree({"web/package.json": json.dumps({"name": "web", "devDependencies": {"msw": "3.0.4"}})}))
        self.assertEqual(code, 0)

    def test_w1_s0_04_a_package_json_that_cannot_be_parsed_fails_closed(self):
        code, output = run(tree({"web/package.json": "{ not json"}))
        self.assertEqual(code, 1)
        self.assertIn("cannot read", output)

    def test_w1_s0_04_a_package_json_with_a_byte_order_mark_is_still_checked(self):
        manifest = "\ufeff" + json.dumps({"name": "web", "msw": {"workerDirectory": ["public"]}})
        code, _ = run(tree({"web/package.json": manifest}))
        self.assertEqual(code, 1)

    def test_w1_s0_04_a_public_folder_is_matched_ignoring_case(self):
        code, _ = run(tree({"web/Public/mockServiceWorker.js": "x"}))
        self.assertEqual(code, 1)

    def test_w1_s0_04_app_code_in_web_or_mobile_must_not_import_the_mocks_or_msw(self):
        for rel, text in (
            ("web/app/page.tsx", 'import { createHandlers } from "@platform/api-mocks";\n'),
            ("web/app/layout.tsx", 'import { setupWorker } from "msw/browser";\n'),
            ("web/lib/dev.ts", 'import { http } from "msw";\n'),
            ("mobile/resident/App.tsx", 'const { createMockServer } = require("@platform/api-mocks/node");\n'),
            ("web/app/boot.ts", "const worker = setupWorker(...handlers);\n"),
            ("web/app/boot.js", 'navigator.serviceWorker.register("/sw.js");\n'),
        ):
            code, output = run(tree({rel: text}))
            self.assertEqual(code, 1, rel)
            self.assertIn(rel, output)

    def test_w1_s0_04_test_files_may_use_the_mocks(self):
        files = {
            "web/app/api-proof.test.tsx": 'import { createMockServer } from "@platform/api-mocks/node";\n',
            "web/app/__tests__/x.ts": 'import { http } from "msw";\n',
            "web/test-support/server.ts": 'import { setupServer } from "msw/node";\n',
            "mobile/guard/offline/sync.spec.ts": 'import { http } from "msw";\n',
        }
        code, output = run(tree(files))
        self.assertEqual(code, 0, output)

    def test_w1_s0_04_the_mock_packages_may_depend_on_each_other_outside_web_and_mobile(self):
        code, _ = run(tree({"packages/api-mocks/src/handlers.ts": 'import { http } from "msw";\n'}))
        self.assertEqual(code, 0)

    def test_w1_s0_04_web_must_list_the_mocks_and_msw_only_as_dev_dependencies(self):
        for field in ("dependencies", "optionalDependencies", "peerDependencies"):
            for name in ("@platform/api-mocks", "msw"):
                code, output = run(tree({"web/package.json": json.dumps({"name": "web", field: {name: "1"}})}))
                self.assertEqual(code, 1, f"{field} {name}")
                self.assertIn(name, output)
        ok = json.dumps({"name": "web", "devDependencies": {"@platform/api-mocks": "workspace:*"}})
        code, _ = run(tree({"web/package.json": ok}))
        self.assertEqual(code, 0)


    def test_w1_s0_05_review_app_code_may_not_reach_the_demo_fixtures_or_generator_by_a_path(self):
        for spec in ("../../packages/api-mocks/fixtures/sunrise-residency/invoices.json", "../../packages/api-mocks/seed/dataset.ts", "../../../packages/api-mocks/src/index.ts", "@platform/api-mocks/fixtures/x.json"):
            code, output = run(tree({"web/app/page.tsx": f'import data from "{spec}";\n'}))
            self.assertEqual(code, 1, spec)
            self.assertIn("web/app/page.tsx", output)

    def test_w1_s0_05_review2_a_template_literal_path_is_caught_too(self):
        code, output = run(tree({"web/app/page.tsx": "const d = await import(`../../packages/api-mocks/fixtures/${name}.json`);\n"}))
        self.assertEqual(code, 1, output)

    def test_w1_s0_05_review_a_test_file_may_load_the_fixtures_by_a_path(self):
        code, output = run(tree({"web/app/page.test.tsx": 'import data from "../../packages/api-mocks/fixtures/sunrise-residency/invoices.json";\n'}))
        self.assertEqual(code, 0, output)

    def test_w1_s0_05_review_the_mock_package_itself_may_name_its_own_folders(self):
        code, output = run(tree({"packages/api-mocks/src/node.ts": 'const f = "../fixtures/sunrise-residency";\n'}))
        self.assertEqual(code, 0, output)

    def test_w1_s0_04_a_missing_root_fails_closed(self):
        code, output = run(os.path.join(tempfile.mkdtemp(), "nowhere"))
        self.assertEqual(code, 2)
        self.assertIn("not a folder", output)

    def test_w1_s0_04_the_real_repository_has_no_mock_service_worker(self):
        code, output = run(REPO)
        self.assertEqual(code, 0, output)


if __name__ == "__main__":
    unittest.main()
