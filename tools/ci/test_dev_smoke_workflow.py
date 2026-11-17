"""Structure tests of .github/workflows/dev-smoke.yml and web/vercel.json (W1-S0-03). Needs pyyaml (the hashed CI tool environment).

The smoke workflow runs after Vercel reports a finished production deployment and checks the deployed page. It must stay
harmless: read-only permissions, no secret, no action, no checkout of code, event data only through env, no address written.
DEV_SMOKE_WORKFLOW_FILE points the tests at another file (the proof script uses it to show that bad samples fail).
"""
import json
import os
import re
import stat
import subprocess
import tempfile
import unittest

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
WORKFLOW = os.environ.get("DEV_SMOKE_WORKFLOW_FILE") or os.path.join(REPO, ".github", "workflows", "dev-smoke.yml")


def text():
    with open(WORKFLOW, encoding="utf-8") as fh:
        return fh.read()


def workflow():
    return yaml.safe_load(text())


def triggers(data):
    return data.get(True, data.get("on"))  # pyyaml reads the key `on` as True


class DevSmokeWorkflowTests(unittest.TestCase):
    def test_w1_s0_03_it_runs_only_on_deployment_status(self):
        on = triggers(workflow())
        self.assertEqual(set(on), {"deployment_status"})
        self.assertNotIn("pull_request_target", text())
        self.assertNotIn("workflow_run", text())

    def test_w1_s0_03_permissions_are_read_only_at_workflow_and_job_level(self):
        data = workflow()
        self.assertEqual(data["permissions"], {"contents": "read"})
        for name, job in data["jobs"].items():
            self.assertEqual(job.get("permissions"), {"contents": "read"}, name)

    def test_w1_s0_03_the_runner_image_is_pinned_not_latest(self):
        self.assertEqual(workflow()["jobs"]["smoke"]["runs-on"], "ubuntu-24.04")

    def test_w1_s0_03_runs_of_one_deployment_do_not_overlap(self):
        concurrency = workflow()["concurrency"]
        self.assertIn("github.event.deployment.id", concurrency["group"])
        self.assertIs(concurrency["cancel-in-progress"], False)

    def test_w1_s0_03_it_uses_no_action_no_checkout_and_no_secret(self):
        data = workflow()
        for job in data["jobs"].values():
            for step in job["steps"]:
                self.assertNotIn("uses", step, step.get("name"))
        self.assertNotIn("secrets.", text())
        self.assertNotIn("GITHUB_TOKEN", text())

    def test_w1_s0_03_it_only_acts_on_a_finished_production_deployment_made_by_the_vercel_app(self):
        condition = workflow()["jobs"]["smoke"]["if"]
        for needle in ("deployment_status.state == 'success'", "startsWith(github.event.deployment.environment, 'Production')", "deployment_status.creator.login == 'vercel[bot]'"):
            self.assertIn(needle, condition)
        # All three must hold: joined by and, never by or.
        body = condition.strip()
        body = body[3:-2].strip() if body.startswith("${{") else body
        self.assertNotIn("||", body)
        self.assertEqual(len(body.split(" && ")), 3, body)

    def test_w1_s0_03_event_data_reaches_the_shell_only_through_env(self):
        job = workflow()["jobs"]["smoke"]
        env_values = [str(v) for step in job["steps"] for v in (step.get("env") or {}).values()]
        self.assertTrue(any("github.event.deployment_status.environment_url" in v for v in env_values))
        self.assertTrue(any("vars.DEV_WEB_URL" in v for v in env_values))
        for step in job["steps"]:
            self.assertNotIn("${{", step.get("run", ""), step.get("name"))

    def test_w1_s0_03_it_checks_the_page_the_noindex_header_and_robots_and_the_mock_worker(self):
        run = "\n".join(step.get("run", "") for step in workflow()["jobs"]["smoke"]["steps"])
        for needle in ("set -euo pipefail", "--proto '=https'", "--tlsv1.2", "--max-time", "x-robots-tag", "noindex", "robots.txt", "Disallow: /", "mockServiceWorker.js", "<title>", "= 404"):
            self.assertIn(needle, run, needle)
        self.assertRegex(run, r"https://\*\)")
        self.assertIn("exit 1", run.split("https://*)", 1)[1].split(";;", 1)[0] + run.split("*)", 1)[1].split(";;", 1)[0])

    def test_w1_s0_03_nothing_can_pass_by_ignoring_a_failure_and_the_job_is_short(self):
        body = text()
        for forbidden in ("|| true", "continue-on-error", "set +e"):
            self.assertNotIn(forbidden, body, forbidden)
        timeout = workflow()["jobs"]["smoke"]["timeout-minutes"]
        self.assertLessEqual(timeout, 5)

    def test_w1_s0_03_no_address_or_domain_is_written(self):
        body = "\n".join(line for line in text().splitlines() if not line.lstrip().startswith("#"))
        self.assertNotRegex(body, r"vercel\.app")
        self.assertNotRegex(body, r"https?://[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


STUB_CURL = r"""#!/bin/bash
# A stand-in for curl that answers from STUB_MODE and records every call in STUB_LOG.
ALL_ARGS="$*"
echo "$*" >> "$STUB_LOG"
out=""; hdr=""; wcode=0; url=""
while [ $# -gt 0 ]; do
  case "$1" in
    -D) hdr="$2"; shift 2 ;;
    -o) out="$2"; shift 2 ;;
    -w) wcode=1; shift 2 ;;
    --proto|--max-time) shift 2 ;;
    -*) shift ;;
    *) url="$1"; shift ;;
  esac
done
[ "$STUB_MODE" = down ] && exit 22
# With -f, curl fails on an error status; without it, it exits 0 and the body is whatever the server sent. The mode "gone" is a
# server that answers 404 with a normal looking page, so only a script that passes -f notices.
failf=0; case " $ALL_ARGS " in *" -fsS "*|*" -f "*|*" -sf "*|*" -fs "*) failf=1 ;; esac
if [ "$STUB_MODE" = gone ] && [ "$failf" = 1 ]; then exit 22; fi
if [ "$STUB_MODE" = swdown ]; then case "$url" in */mockServiceWorker.js) [ "$wcode" = 1 ] && printf 000; exit 28 ;; esac; fi
case "$url" in
  */mockServiceWorker.js) if [ "$wcode" = 1 ]; then [ "$STUB_MODE" = worker ] && printf 200 || printf 404; fi; exit 0 ;;
  */robots.txt)
    if [ "$STUB_MODE" = allow ]; then body='User-Agent: *\nAllow: /\n'; else body='User-Agent: *\nDisallow: /\n'; fi
    if [ -n "$out" ]; then printf "$body" > "$out"; else printf "$body"; fi
    exit 0 ;;
esac
if [ -n "$hdr" ]; then
  { printf 'HTTP/2 200\r\n'; [ "$STUB_MODE" = noheader ] || printf 'X-Robots-Tag: noindex, nofollow, noarchive\r\n'; } > "$hdr"
fi
if [ -n "$out" ]; then
  if [ "$STUB_MODE" = notitle ]; then printf '<html></html>' > "$out"; else printf '<html><head><title>Page</title></head></html>' > "$out"; fi
fi
exit 0
"""


class SmokeScriptBehaviourTests(unittest.TestCase):
    """Runs the script of the workflow under bash with a stub curl and sleep, so the properties are shown by running it."""

    @classmethod
    def setUpClass(cls):
        steps = workflow()["jobs"]["smoke"]["steps"]
        cls.script = "\n".join(step["run"] for step in steps if "run" in step)
        cls.bin = tempfile.mkdtemp(prefix="w1-s0-03-stubs-")
        for name, body in (("curl", STUB_CURL), ("sleep", '#!/bin/bash\necho "sleep $*" >> "$STUB_SLEEP_LOG"\n')):
            path = os.path.join(cls.bin, name)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(body)
            os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC)

    def run_script(self, deployment_url="https://deploy.invalid", dev_web_url="", mode="good"):
        work = tempfile.mkdtemp(prefix="w1-s0-03-smoke-")
        log = os.path.join(work, "calls.log")
        open(log, "w").close()
        sleeps = os.path.join(work, "sleeps.log")
        open(sleeps, "w").close()
        env = {"PATH": self.bin + os.pathsep + "/usr/bin:/bin", "DEPLOYMENT_URL": deployment_url, "DEV_WEB_URL": dev_web_url, "STUB_MODE": mode, "STUB_LOG": log, "STUB_SLEEP_LOG": sleeps}
        result = subprocess.run(["bash", "-c", self.script], cwd=work, env=env, capture_output=True, text=True, timeout=60)
        with open(sleeps, encoding="utf-8") as fh:
            self.sleep_calls = fh.read().splitlines()
        with open(log, encoding="utf-8") as fh:
            return result, fh.read()

    def test_w1_s0_03_a_good_deployment_passes(self):
        result, _ = self.run_script()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_w1_s0_03_an_empty_or_non_https_or_user_info_address_is_refused_before_any_request(self):
        for url in ("", "http://deploy.invalid", "ftp://deploy.invalid", "deploy.invalid", "https://user@deploy.invalid", "https://user:pw@deploy.invalid", "-oProxy"):
            result, calls = self.run_script(deployment_url=url)
            self.assertNotEqual(result.returncode, 0, url)
            self.assertEqual(calls, "", url)

    def test_w1_s0_03_the_repository_variable_wins_over_the_deployment_address(self):
        result, calls = self.run_script(deployment_url="https://deploy.invalid", dev_web_url="https://alias.invalid")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("https://alias.invalid/", calls)
        self.assertNotIn("deploy.invalid", calls)

    def test_w1_s0_03_every_request_is_https_only_and_has_a_timeout(self):
        _, calls = self.run_script()
        lines = [line for line in calls.splitlines() if line.strip()]
        self.assertGreaterEqual(len(lines), 3)
        for line in lines:
            self.assertIn("--proto =https", line)
            self.assertIn("--max-time", line)

    def test_w1_s0_03_each_broken_deployment_makes_the_job_fail(self):
        for mode in ("noheader", "notitle", "allow", "worker"):
            result, _ = self.run_script(mode=mode)
            self.assertNotEqual(result.returncode, 0, mode)

    def test_w1_s0_03_an_unreachable_or_protected_deployment_is_retried_then_fails_with_a_hint(self):
        result, calls = self.run_script(mode="down")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(len([line for line in calls.splitlines() if "page.html" in line]), 6)
        self.assertIn("DEV_WEB_URL", result.stdout + result.stderr)

    def test_w1_s0_03_a_deployment_that_answers_404_is_a_failure_because_curl_is_told_to_fail_on_errors(self):
        result, _ = self.run_script(mode="gone")
        self.assertNotEqual(result.returncode, 0)

    def test_w1_s0_03_retries_wait_ten_seconds_between_attempts(self):
        result, _ = self.run_script(mode="down")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.sleep_calls.count("sleep 10"), 6)

    def test_w1_s0_03_a_network_error_on_the_mock_worker_check_is_retried_then_fails(self):
        result, calls = self.run_script(mode="swdown")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(len([line for line in calls.splitlines() if "mockServiceWorker.js" in line]), 3)

    def test_w1_s0_03_the_robots_check_reads_a_file_so_curl_is_never_cut_off_by_grep(self):
        self.assertNotRegex(self.script, r"fetch [^\n]*\|\s*grep")
        self.assertIn("-o robots.txt", self.script)

    def test_w1_s0_03_every_page_fetch_is_retried_not_only_the_first(self):
        script = self.script
        self.assertRegex(script, r'fetch "\$base/robots.txt"')
        self.assertIn("for _ in 1 2 3 4 5 6", script.split("fetch()", 1)[1].split("}", 1)[0])


class VercelJsonTests(unittest.TestCase):
    def config(self):
        with open(os.path.join(REPO, "web", "vercel.json"), encoding="utf-8") as fh:
            return json.load(fh)

    def test_w1_s0_03_vercel_json_installs_with_the_same_flags_as_ci(self):
        command = self.config()["installCommand"]
        for flag in ("--frozen-lockfile", "--ignore-scripts", "--ignore-pnpmfile"):
            self.assertIn(flag, command)
        self.assertTrue(command.startswith("cd .. && pnpm install"))

    def test_w1_s0_03_vercel_json_holds_only_build_settings_never_values_or_addresses(self):
        config = self.config()
        self.assertEqual(set(config), {"framework", "installCommand", "buildCommand"})
        self.assertEqual(config["framework"], "nextjs")
        self.assertEqual(config["buildCommand"], "pnpm exec next build")
        body = json.dumps(config)
        self.assertNotRegex(body, r"https?://")
        self.assertNotRegex(body, r"(?i)token|secret|password|key")


class OtherFilesTests(unittest.TestCase):
    def test_w1_s0_03_no_mock_service_worker_or_public_folder_is_added_to_the_web_app(self):
        self.assertFalse(os.path.exists(os.path.join(REPO, "web", "public", "mockServiceWorker.js")))


if __name__ == "__main__":
    unittest.main()
