"""Structure tests of .github/workflows/ci.yml (W1-S0-02). Standard library only (the workflow is read as text).

They tie the gate to the job list and keep the workflow honest: every job is a dependency of ci-gate, ci-gate always
runs, nothing can fail silently, every action is pinned to a full commit SHA with a version comment, permissions are
read-only, and no untrusted event data reaches a shell script.
"""
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
WORKFLOW = os.environ.get("CI_WORKFLOW_FILE") or os.path.join(HERE, "..", "..", ".github", "workflows", "ci.yml")


def read():
    with open(WORKFLOW, encoding="utf-8") as fh:
        return fh.read()


def job_names(text):
    body = text.split("\njobs:\n", 1)[1]
    return re.findall(r"(?m)^  ([a-z][a-z0-9-]*):\s*$", body)


class WorkflowTests(unittest.TestCase):
    def test_w1_s0_02_ci_gate_needs_every_other_job(self):
        text = read()
        jobs = job_names(text)
        self.assertIn("ci-gate", jobs)
        gate = text.split("\n  ci-gate:\n", 1)[1]
        needs = re.search(r"(?m)^    needs: \[([^\]]*)\]", gate)
        self.assertIsNotNone(needs, "ci-gate has no needs list")
        listed = {n.strip() for n in needs.group(1).split(",") if n.strip()}
        self.assertEqual(listed, set(jobs) - {"ci-gate"})

    def test_w1_s0_02_ci_gate_runs_even_when_dependencies_fail(self):
        gate = read().split("\n  ci-gate:\n", 1)[1]
        self.assertRegex(gate, r"(?m)^    if: \$\{\{ always\(\) \}\}\s*$")

    def test_w1_s0_02_nothing_can_fail_silently(self):
        text = read()
        self.assertNotIn("continue-on-error", text)
        self.assertNotRegex(text, r"\|\|\s*(true|:)\b")

    def test_w1_s0_02_every_action_is_pinned_to_a_full_sha_with_a_version_comment(self):
        uses = re.findall(r"(?m)^\s+uses:\s*(.+)$", read())
        self.assertTrue(uses)
        for line in uses:
            self.assertRegex(line, r"^[\w./-]+@[0-9a-f]{40} # v\d+\.\d+\.\d+$", line)

    def test_w1_s0_02_permissions_are_read_only_and_no_dangerous_trigger(self):
        text = read()
        self.assertRegex(text, r"(?m)^permissions:\n  contents: read\n")
        self.assertNotIn("pull_request_target", text)
        self.assertNotIn("workflow_run", text)
        self.assertNotRegex(text, r"(?m)^\s+permissions:\n\s+(contents|actions|id-token|pull-requests): write")

    def test_w1_s0_02_no_untrusted_event_data_in_run_scripts(self):
        text = read()
        for block in re.findall(r"(?ms)^\s+run: [|>]?-?\n?(.*?)(?=^\s+- name:|^\s+env:|\Z)", text):
            self.assertNotRegex(block, r"\$\{\{\s*github\.(event|head_ref|base_ref)", block)
        for line in re.findall(r"(?m)^\s+run: (.+)$", text):
            self.assertNotRegex(line, r"\$\{\{\s*github\.(event|head_ref|base_ref)", line)

    def test_w1_s0_02_gitleaks_scan_uses_the_approved_config_after_the_gate(self):
        text = read()
        gate = text.index("check_gitleaks_config.sh")
        scan = text.index("gitleaks\" git --redact")
        self.assertLess(gate, scan)
        self.assertIn("--config tools/ci/gitleaks.toml", text)

    def test_w1_s0_02_every_job_has_a_timeout_and_a_fixed_runner(self):
        text = read()
        jobs = job_names(text)
        self.assertEqual(len(re.findall(r"(?m)^    timeout-minutes: \d+$", text)), len(jobs))
        self.assertEqual(len(re.findall(r"(?m)^    runs-on: ubuntu-24\.04$", text)), len(jobs))

    def test_w1_s0_06_config_check_job_validates_config_with_the_hashed_tools(self):
        text = read()
        self.assertIn("config-check", job_names(text))
        job = text.split("\n  config-check:\n", 1)[1].split("\n  tokens:\n", 1)[0]
        self.assertIn("--require-hashes -r tools/ci/requirements-ci.txt", job)
        self.assertIn("python3 scripts/config/validate_config.py config", job)

    def test_w1_s0_06_tokens_job_runs_config_tests_and_fails_on_stale_generated_files(self):
        text = read()
        self.assertIn("tokens", job_names(text))
        job = text.split("\n  tokens:\n", 1)[1].split("\n  brand-lint:\n", 1)[0]
        self.assertIn("--frozen-lockfile", job)
        self.assertIn("pnpm --filter @platform/config test", job)
        self.assertIn("pnpm --filter @platform/config run tokens", job)
        self.assertIn("git status --porcelain -- packages/config/generated", job)

    def test_w1_s0_06_brand_lint_reads_the_live_config_not_the_starter_copy(self):
        job = read().split("\n  brand-lint:\n", 1)[1].split("\n  licences:\n", 1)[0]
        self.assertIn("python3 scripts/config/brand_lint.py config backend web mobile packages", job)
        self.assertNotIn("docs/04-specs/config/starter", job)


if __name__ == "__main__":
    unittest.main()
