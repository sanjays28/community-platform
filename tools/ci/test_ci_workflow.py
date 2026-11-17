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

    def test_w1_s0_04_gen_client_job_regenerates_the_client_and_mocks_and_fails_on_stale_files(self):
        text = read()
        self.assertIn("gen-client", job_names(text))
        job = text.split("\n  gen-client:\n", 1)[1].split("\n  openapi-breaking:\n", 1)[0]
        self.assertIn("--frozen-lockfile", job)
        self.assertIn("pnpm --filter @platform/api-client test", job)
        self.assertIn("pnpm --filter @platform/api-mocks test", job)
        self.assertIn("pnpm --filter @platform/api-client run generate", job)
        self.assertIn("pnpm --filter @platform/api-mocks run generate", job)
        self.assertIn("git status --porcelain -- packages/api-client/generated packages/api-mocks/generated", job)
        self.assertIn("python3 tools/ci/check_no_mock_service_worker.py", job)

    def test_w1_s0_04_openapi_breaking_job_checks_out_the_history_and_runs_the_check_script(self):
        text = read()
        self.assertIn("openapi-breaking", job_names(text))
        job = text.split("\n  openapi-breaking:\n", 1)[1].split("\n  brand-lint:\n", 1)[0]
        self.assertIn("fetch-depth: 0", job)  # a push of several commits is compared with the commit before the push
        self.assertIn("OPENAPI_BASE_SHA: ${{ github.event_name == 'push' && github.event.before || '' }}", job)
        self.assertIn("bash tools/ci/install_oasdiff.sh", job)
        self.assertIn("--require-hashes -r tools/ci/requirements-ci.txt", job)
        self.assertIn("bash tools/ci/check_openapi_breaking.sh", job)

    def test_w1_s0_04_the_proof_job_installs_oasdiff_for_the_breaking_change_rows(self):
        proof = read().split("\n  ci-proof:\n", 1)[1].split("\n  ci-gate:\n", 1)[0]
        self.assertIn("bash tools/ci/install_oasdiff.sh", proof)
        self.assertIn("OASDIFF_BIN", proof)

    def test_w1_s0_04_makefile_gen_client_runs_both_generators_and_is_no_longer_the_failing_stub(self):
        with open(os.path.join(HERE, "..", "..", "Makefile"), encoding="utf-8") as fh:
            makefile = fh.read()
        target = makefile.split("\ngen-client:\n", 1)[1].split("\n\n", 1)[0]
        self.assertIn("pnpm --filter @platform/api-client run generate", target)
        self.assertIn("pnpm --filter @platform/api-mocks run generate", target)
        self.assertNotIn("exit 1", target)
        self.assertNotIn("not implemented", target)

    def test_w1_s0_05_demo_data_job_regenerates_the_fixtures_and_fails_on_stale_or_unsafe_files(self):
        text = read()
        self.assertIn("demo-data", job_names(text))
        job = text.split("\n  demo-data:\n", 1)[1].split("\n  openapi-breaking:\n", 1)[0]
        self.assertIn("--frozen-lockfile", job)
        self.assertIn("pnpm --filter @platform/api-mocks test", job)
        self.assertIn("pnpm --filter @platform/api-mocks run seed-demo", job)
        self.assertIn("git status --porcelain -- packages/api-mocks/fixtures", job)
        self.assertIn("python3 tools/ci/check_fixtures_fiction.py", job)
        self.assertIn("python3 tools/ci/check_fixtures_fiction.py --source-dir packages/api-mocks/seed", job)

    def test_w1_s0_05_review_demo_data_job_steps_cannot_pass_by_skipping(self):
        job = read().split("\n  demo-data:\n", 1)[1].split("\n  openapi-breaking:\n", 1)[0]
        lines = [line.strip() for line in job.splitlines()]
        # Each check is its own step with the exact command, so one cannot hide inside another one's text.
        for command in (
            "run: pnpm --filter @platform/api-mocks test",
            "run: pnpm --filter @platform/api-mocks run seed-demo",
            "run: python3 tools/ci/check_fixtures_fiction.py",
            "run: python3 tools/ci/check_fixtures_fiction.py --source-dir packages/api-mocks/seed",
        ):
            self.assertIn(command, lines, command)
        # The staleness check fails on any difference, including new and deleted files, and nothing can make a step pass.
        self.assertIn('git status --porcelain -- packages/api-mocks/fixtures > "$RUNNER_TEMP/fixture-changes.txt"', lines)
        self.assertIn('test ! -s "$RUNNER_TEMP/fixture-changes.txt"', lines)
        for forbidden in ("|| true", "continue-on-error", "if:", "paths:", "paths-ignore:"):
            self.assertNotIn(forbidden, job, forbidden)
        # The fixtures must be regenerated before they are compared.
        text = "\n".join(lines)
        self.assertLess(text.index("seed-demo"), text.index("git status --porcelain -- packages/api-mocks/fixtures"))

    def test_w1_s0_03_api_image_job_checks_builds_runs_and_tears_down_without_secrets_or_extra_access(self):
        text = read()
        self.assertIn("api-image", job_names(text))
        job = text.split("\n  api-image:\n", 1)[1].split("\n  ci-proof:\n", 1)[0]
        lines = [line.strip() for line in job.splitlines()]
        self.assertIn("run: python3 tools/ci/check_infra_docker.py", lines)
        self.assertIn("--require-hashes -r tools/ci/requirements-ci.txt", job)  # the checker runs in the hashed CI tool environment
        self.assertIn("docker build -f infra/docker/api/Dockerfile -t api-image-ci:test .", job)
        for needle in ("/v1/health", "/docs", "/openapi.json", "docker compose -f infra/docker/docker-compose.yml config -q", "up -d --wait", "down -v"):
            self.assertIn(needle, job, needle)
        # Ports are published on loopback only, the job has no secret, no login, no extra privilege and cannot pass by ignoring a failure.
        self.assertNotIn("secrets.", job)
        for forbidden in ("|| true", "continue-on-error", "--privileged", "--network host", "docker login", "--cap-add", "pull_request_target"):
            self.assertNotIn(forbidden, job, forbidden)
        docker_runs = [line for line in job.splitlines() if "docker run" in line]
        self.assertTrue(docker_runs)
        for line in docker_runs:
            for publish in re.findall(r"(?:^|\s)(?:-p|--publish)[ =]([^ ]+)", line):
                self.assertTrue(publish.startswith("127.0.0.1:"), publish)
        # Every curl has a time limit, so no step can hang until the job timeout.
        for line in job.splitlines():
            if re.search(r"\bcurl\b", line) and "docker" not in line.split("curl", 1)[0]:
                self.assertIn("--max-time", line, line.strip())
        # Nested .env files must not be inside the image; the logs are shown when a check fails; a registry hiccup is retried.
        self.assertIn("nested_env=$(docker exec api-ci find /app -name '.env*')", job)  # its own statement, so a failing command stops the step
        self.assertIn('test -z "$nested_env"', job)
        self.assertNotIn('test -z "$(', job)  # a command substitution inside test would let a failing command pass silently
        self.assertIn("docker logs api-ci", job)
        self.assertEqual(job.count("for _ in 1 2 3; do"), 2)  # the build and the compose start are each retried
        self.assertIn("pg_isready -h 127.0.0.1", job)
        self.assertIn("persist-credentials: false", job)
        timeout = re.search(r"timeout-minutes: (\d+)", job)
        self.assertIsNotNone(timeout)
        self.assertLessEqual(int(timeout.group(1)), 10)
        # The services are torn down by a trap, so it also happens when a check in the same step fails.
        self.assertIn("trap 'docker compose -f infra/docker/docker-compose.yml down -v >/dev/null 2>&1' EXIT", job)
        self.assertLess(job.index("trap 'docker compose"), job.index("up -d --wait"))
        # The throwaway password is generated in the run and masked; no literal password is written.
        self.assertIn("openssl rand -hex 16", job)
        self.assertIn("::add-mask::", job)
        # psql over TCP needs the password, and it reaches the container only through the environment of that one command.
        psql = [line for line in job.splitlines() if " psql " in line]
        self.assertEqual(len(psql), 1)
        self.assertIn('exec -T -e PGPASSWORD="$APP_DB_PASSWORD" db psql -h 127.0.0.1', psql[0])
        # Every use of the variable is one of four known lines: made, masked, exported, passed to psql. Never echoed, logged or written to a file.
        allowed = ("APP_DB_PASSWORD=$(openssl rand -hex 16)", 'echo "::add-mask::$APP_DB_PASSWORD"', "export APP_DB_PASSWORD APP_DB_PORT=", 'exec -T -e PGPASSWORD="$APP_DB_PASSWORD" db psql')
        for line in job.splitlines():
            if "APP_DB_PASSWORD" in line:
                self.assertTrue(any(a in line for a in allowed), line.strip())
                if "psql" not in line:
                    self.assertNotRegex(line, r">\s*[^&\s]", "the password must never be redirected to a file: " + line.strip())
        self.assertNotIn("GITHUB_ENV", job)
        self.assertNotIn("GITHUB_OUTPUT", job)

    def test_w1_s0_03_the_proof_job_shows_the_docker_checker_fails_on_bad_samples(self):
        proof = read().split("\n  ci-proof:\n", 1)[1].split("\n  ci-gate:\n", 1)[0]
        self.assertIn("run-ci.sh", proof)
        with open(os.path.join(HERE, "..", "ci-proof", "run-ci.sh"), encoding="utf-8") as fh:
            script = fh.read()
        for needle in ("check_infra_docker.py", "not pinned by digest", "not bound to 127.0.0.1", "non-root"):
            self.assertIn(needle, script, needle)
        for row in ("docker files: an image without a digest", "docker files: the latest tag", "docker files: a port not bound to loopback", "docker files: a literal password",
                    "docker files: privileged mode", "docker files: the docker socket mounted", "docker files: an image running as root", "docker files: ADD of a URL",
                    "docker files: a base image without a digest", "docker files: .dockerignore with root-only .env patterns", "dependabot config: no docker entries",
                    "dependabot config: no python ignore rule", "dependabot config: no postgres ignore rule", "dependabot config: postgres minor updates ignored", "dependabot config: an ignore rule without update-types",
                    "dependabot config: a bare rule in flow style", "dependabot config: a wildcard rule that ignores patch updates"):
            self.assertRegex(script, r'expect_fail_with "' + re.escape(row) + '"', row)

    def test_w1_s0_03_the_proof_script_shows_the_dev_smoke_workflow_fails_on_bad_samples(self):
        with open(os.path.join(HERE, "..", "ci-proof", "run-ci.sh"), encoding="utf-8") as fh:
            script = fh.read()
        for needle in ("DEV_SMOKE_WORKFLOW_FILE", "test_dev_smoke_workflow", "pull_request_target", "secrets.", "continue-on-error"):
            self.assertIn(needle, script, needle)
        for row in ("dev-smoke: a secret", "dev-smoke: an action or checkout", "dev-smoke: event data inside the shell script", "dev-smoke: the conditions joined by or",
                    "dev-smoke: the noindex check removed", "dev-smoke: a non-https address accepted", "dev-smoke: write permission", "dev-smoke: a domain written in the file"):
            self.assertRegex(script, r'expect_fail_with "' + re.escape(row) + '"', row)

    def test_w1_s0_05_makefile_seed_demo_runs_the_generator_and_is_no_longer_the_failing_stub(self):
        with open(os.path.join(HERE, "..", "..", "Makefile"), encoding="utf-8") as fh:
            makefile = fh.read()
        target = makefile.split("\nseed-demo:\n", 1)[1].split("\n\n", 1)[0]
        self.assertIn("pnpm --filter @platform/api-mocks run seed-demo", target)
        self.assertNotIn("exit 1", target)
        self.assertNotIn("not implemented", target)


if __name__ == "__main__":
    unittest.main()
