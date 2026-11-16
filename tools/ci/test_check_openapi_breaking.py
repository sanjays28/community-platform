"""Tests for tools/ci/check_openapi_breaking.sh and the oasdiff severity file (W1-S0-04). Needs pyyaml and git.

The script is copied into a throwaway repository layout with a stub oasdiff, so nothing here needs the real oasdiff
(the proof rows in tools/ci-proof/run-ci.sh run the real binary against real samples). Temporary folders are left in place.
"""
import os
import re
import shutil
import stat
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SCRIPT = os.path.join(HERE, "check_openapi_breaking.sh")
SEVERITY = os.path.join(HERE, "oasdiff-severity.txt")
SAMPLES = os.path.join(HERE, "make_breaking_samples.py")
DEPRECATED_CHECK = os.path.join(HERE, "check_deprecated_removals.py")
CONTRACT = "docs/04-specs/api/openapi.yaml"

# The removal checks oasdiff v1.37.0 reports at info level that the severity file raises to error. The five
# "*-with-deprecation" checks are NOT here on purpose: oasdiff never reports them (a past sunset date is "sanctioned"),
# so check_deprecated_removals.py covers those cases instead.
EXPECTED_IDS = {
    "api-operation-id-removed",
    "api-schema-removed",
    "response-optional-property-removed",
    "response-optional-write-only-property-removed",
    "response-required-write-only-property-removed",
    "response-property-enum-value-removed",
    "optional-response-header-removed",
    "response-non-success-status-removed",
}
DROPPED_IDS = {
    "api-removed-with-deprecation",
    "api-path-removed-with-deprecation",
    "request-parameter-removed-with-deprecation",
    "request-property-removed-with-deprecation",
    "response-required-property-removed-with-deprecation",
}
GOOD = "openapi: 3.0.3\npaths:\n  /v1/a:\n    get:\n      operationId: a\n"


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def make_tree(severity=True, deprecated_check=True):
    """A throwaway repo layout: tools/ci scripts plus a stub oasdiff that records its arguments and exits with STUB_EXIT."""
    root = tempfile.mkdtemp(prefix="w1-s0-04-breaking-")
    os.makedirs(os.path.join(root, "tools", "ci"))
    os.makedirs(os.path.join(root, "docs", "04-specs", "api"))
    shutil.copy(SCRIPT, os.path.join(root, "tools", "ci", "check_openapi_breaking.sh"))
    if severity:
        shutil.copy(SEVERITY, os.path.join(root, "tools", "ci", "oasdiff-severity.txt"))
    if deprecated_check:
        shutil.copy(DEPRECATED_CHECK, os.path.join(root, "tools", "ci", "check_deprecated_removals.py"))
    stub = os.path.join(root, "oasdiff-stub")
    with open(stub, "w", encoding="utf-8") as fh:
        fh.write('#!/bin/sh\necho "$@" >> "$STUB_LOG"\ncp "$2" "$STUB_LOG.base"\nexit "${STUB_EXIT:-0}"\n')
    os.chmod(stub, os.stat(stub).st_mode | stat.S_IXUSR)
    return root, stub


def run(root, stub, args=(), stub_exit="0", base_sha=None):
    log = os.path.join(root, "stub.log")
    env = dict(os.environ, OASDIFF_BIN=stub, STUB_LOG=log, STUB_EXIT=stub_exit)
    env.pop("OPENAPI_BASE_SHA", None)
    if base_sha is not None:
        env["OPENAPI_BASE_SHA"] = base_sha
    result = subprocess.run(["bash", os.path.join(root, "tools", "ci", "check_openapi_breaking.sh"), *args], capture_output=True, text=True, env=env, cwd=root)
    return result.returncode, result.stdout + result.stderr, read(log) if os.path.exists(log) else ""


def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


class SeverityFileTests(unittest.TestCase):
    def test_w1_s0_04_severity_file_has_exactly_the_eight_working_ids_at_error_level(self):
        lines = read(SEVERITY).splitlines()
        self.assertTrue(all(re.fullmatch(r"[a-z0-9-]+ err", line) for line in lines), "one 'check-id err' per line, no comments (oasdiff rejects them)")
        self.assertEqual({line.split()[0] for line in lines}, EXPECTED_IDS)
        self.assertEqual(len(lines), len(set(lines)), "no duplicate lines")

    def test_w1_s0_04_dropped_ids_that_oasdiff_never_reports_are_not_in_the_file(self):
        self.assertFalse({line.split()[0] for line in read(SEVERITY).splitlines()} & DROPPED_IDS)

    def test_w1_s0_04_every_id_in_the_severity_file_has_a_proof_row(self):
        """Each ID needs a sample in the builder that must fail with that ID (run-ci.sh turns every sample into a row)."""
        text = read(SAMPLES)
        fail_ids = set(re.findall(r'add\("[^"]+", "fail", "([a-z0-9-]+)"', text))
        for line in read(SEVERITY).splitlines():
            self.assertIn(line.split()[0], fail_ids, f"{line.split()[0]} has no proof sample in make_breaking_samples.py")

    def test_w1_s0_04_every_dropped_deprecation_case_has_a_sample_for_the_new_check(self):
        text = read(SAMPLES)
        for check in DROPPED_IDS:
            self.assertIn(f'"fail", "{check}"', text, f"the {check} scenario must keep its sample (now caught by check_deprecated_removals.py)")

    def test_w1_s0_04_proof_rows_run_every_sample_of_the_builder(self):
        proof = read(os.path.join(REPO, "tools", "ci-proof", "run-ci.sh"))
        self.assertIn("make_breaking_samples.py", proof)
        self.assertIn("samples.tsv", proof)


class ScriptContractTests(unittest.TestCase):
    def test_w1_s0_04_script_passes_the_severity_file_and_fail_on_warn_to_oasdiff(self):
        text = read(SCRIPT)
        self.assertIn('--severity-levels "$severity"', text)
        self.assertIn("--fail-on WARN", text)
        self.assertIn("oasdiff-severity.txt", text)

    def test_w1_s0_04_script_calls_the_deprecated_removals_check(self):
        self.assertIn("check_deprecated_removals.py", read(SCRIPT))

    def test_w1_s0_04_script_has_no_way_to_skip_either_check(self):
        text = read(SCRIPT)
        self.assertNotRegex(text, r"\|\|\s*(true|:)\b")
        self.assertNotIn("continue-on-error", text)
        self.assertNotRegex(text, r"(?m)^\s*set \+e")


class ScriptBehaviourTests(unittest.TestCase):
    def test_w1_s0_04_explicit_files_run_oasdiff_with_the_severity_file_and_the_deprecated_check(self):
        root, stub = make_tree()
        base, head = os.path.join(root, "base.yaml"), os.path.join(root, "head.yaml")
        write(base, GOOD)
        write(head, GOOD)
        code, output, log = run(root, stub, [base, head])
        self.assertEqual(code, 0, output)
        self.assertIn(f"breaking {base} {head}", log)
        self.assertIn("--severity-levels " + os.path.join(root, "tools", "ci", "oasdiff-severity.txt"), log)
        self.assertIn("--fail-on WARN", log)
        self.assertIn("no deprecated item was removed", output)

    def test_w1_s0_04_oasdiff_failure_fails_the_script(self):
        root, stub = make_tree()
        base, head = os.path.join(root, "base.yaml"), os.path.join(root, "head.yaml")
        write(base, GOOD)
        write(head, GOOD)
        code, _, _ = run(root, stub, [base, head], stub_exit="1")
        self.assertNotEqual(code, 0)

    def test_w1_s0_04_deprecated_removal_fails_the_script_even_when_oasdiff_passes(self):
        root, stub = make_tree()
        base, head = os.path.join(root, "base.yaml"), os.path.join(root, "head.yaml")
        write(base, "openapi: 3.0.3\npaths:\n  /v1/a:\n    get:\n      deprecated: true\n")
        write(head, "openapi: 3.0.3\npaths:\n  /v1/b:\n    get:\n      operationId: b\n")
        code, output, _ = run(root, stub, [base, head])
        self.assertNotEqual(code, 0)
        self.assertIn("GET /v1/a", output)

    def test_w1_s0_04_both_checks_run_even_when_the_first_one_fails(self):
        root, stub = make_tree()
        base, head = os.path.join(root, "base.yaml"), os.path.join(root, "head.yaml")
        write(base, "openapi: 3.0.3\npaths:\n  /v1/a:\n    get:\n      deprecated: true\n")
        write(head, "openapi: 3.0.3\npaths:\n  /v1/b:\n    get:\n      operationId: b\n")
        code, output, log = run(root, stub, [base, head], stub_exit="1")
        self.assertNotEqual(code, 0)
        self.assertIn("breaking", log)
        self.assertIn("GET /v1/a", output)

    def test_w1_s0_04_missing_severity_file_fails_closed(self):
        root, stub = make_tree(severity=False)
        base, head = os.path.join(root, "base.yaml"), os.path.join(root, "head.yaml")
        write(base, GOOD)
        write(head, GOOD)
        code, output, log = run(root, stub, [base, head])
        self.assertNotEqual(code, 0)
        self.assertIn("severity", output)
        self.assertEqual(log, "", "oasdiff must not run without the severity file")

    def test_w1_s0_04_missing_oasdiff_binary_fails_closed(self):
        root, _ = make_tree()
        base, head = os.path.join(root, "base.yaml"), os.path.join(root, "head.yaml")
        write(base, GOOD)
        write(head, GOOD)
        code, output, _ = run(root, os.path.join(root, "no-such-oasdiff"), [base, head])
        self.assertNotEqual(code, 0)
        self.assertIn("oasdiff", output)

    def test_w1_s0_04_unreadable_base_file_fails_closed(self):
        root, stub = make_tree()
        head = os.path.join(root, "head.yaml")
        write(head, GOOD)
        code, _, _ = run(root, stub, [os.path.join(root, "missing.yaml"), head])
        self.assertNotEqual(code, 0)


class GitBaseTests(unittest.TestCase):
    """Without arguments the base is the contract in HEAD^ (CI checks out with fetch-depth 2)."""

    def git(self, root, *args):
        subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", *args], cwd=root, check=True, capture_output=True)

    def repo(self, first_has_contract, second_text):
        root, stub = make_tree()
        self.git(root, "init", "-q")
        write(os.path.join(root, "README.txt"), "x")
        if first_has_contract:
            write(os.path.join(root, CONTRACT), GOOD)
        self.git(root, "add", "-A")
        self.git(root, "commit", "-q", "-m", "first")
        write(os.path.join(root, CONTRACT), second_text)
        self.git(root, "add", "-A")
        self.git(root, "commit", "-q", "-m", "second")
        return root, stub

    def test_w1_s0_04_base_is_the_contract_in_the_parent_commit(self):
        root, stub = self.repo(True, GOOD + "      summary: changed\n")
        code, output, log = run(root, stub)
        self.assertEqual(code, 0, output)
        self.assertRegex(log, r"breaking \S+ " + re.escape(os.path.join(root, CONTRACT)))

    def test_w1_s0_04_contract_that_did_not_exist_on_the_base_passes_without_calling_oasdiff(self):
        root, stub = self.repo(False, GOOD)
        code, output, log = run(root, stub)
        self.assertEqual(code, 0, output)
        self.assertIn("did not exist", output)
        self.assertEqual(log, "")

    def test_w1_s0_04_no_parent_commit_fails_closed(self):
        root, stub = make_tree()
        self.git(root, "init", "-q")
        write(os.path.join(root, CONTRACT), GOOD)
        self.git(root, "add", "-A")
        self.git(root, "commit", "-q", "-m", "only")
        code, output, log = run(root, stub)
        self.assertNotEqual(code, 0)
        self.assertIn("fetch-depth", output)
        self.assertEqual(log, "")

    def three_commits(self):
        """Commit 1 has the base contract, commit 2 changes it, commit 3 changes it again."""
        root, stub = make_tree()
        self.git(root, "init", "-q")
        shas = []
        for index, text in enumerate((GOOD, GOOD + "      summary: one\n", GOOD + "      summary: two\n"), 1):
            write(os.path.join(root, CONTRACT), text)
            self.git(root, "add", "-A")
            self.git(root, "commit", "-q", "-m", f"commit {index}")
            shas.append(subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, check=True).stdout.strip())
        return root, stub, shas

    def test_w1_s0_04_a_push_of_several_commits_is_compared_with_the_commit_before_the_push(self):
        root, stub, shas = self.three_commits()
        code, output, _ = run(root, stub, base_sha=shas[0])
        self.assertEqual(code, 0, output)
        self.assertEqual(read(os.path.join(root, "stub.log.base")), GOOD, "the base must be the contract of the commit before the push, not of HEAD^")

    def test_w1_s0_04_without_a_base_sha_the_base_is_still_the_parent_commit(self):
        root, stub, shas = self.three_commits()
        run(root, stub)
        self.assertEqual(read(os.path.join(root, "stub.log.base")), GOOD + "      summary: one\n")

    def test_w1_s0_04_an_all_zero_base_sha_means_a_new_branch_and_falls_back_to_the_parent(self):
        root, stub, shas = self.three_commits()
        code, output, _ = run(root, stub, base_sha="0" * 40)
        self.assertEqual(code, 0, output)
        self.assertEqual(read(os.path.join(root, "stub.log.base")), GOOD + "      summary: one\n")

    def test_w1_s0_04_a_base_sha_that_is_not_in_the_checkout_fails_closed(self):
        root, stub, _ = self.three_commits()
        code, output, log = run(root, stub, base_sha="1" * 40)
        self.assertNotEqual(code, 0)
        self.assertIn("fetch-depth: 0", output)
        self.assertEqual(log, "")

    def test_w1_s0_04_a_base_sha_that_is_not_a_full_commit_id_is_refused(self):
        root, stub, _ = self.three_commits()
        for bad in ("HEAD~2", "--help", "main", "abc123", "$(touch x)"):
            code, output, log = run(root, stub, base_sha=bad)
            self.assertNotEqual(code, 0, bad)
            self.assertIn("40", output)
            self.assertEqual(log, "", bad)


if __name__ == "__main__":
    unittest.main()
