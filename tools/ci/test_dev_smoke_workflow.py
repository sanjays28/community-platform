"""Structure tests of .github/workflows/dev-smoke.yml and web/vercel.json (W1-S0-03). Needs pyyaml (the hashed CI tool environment).

The smoke workflow runs after Vercel reports a finished production deployment and checks the deployed page. It must stay
harmless: read-only permissions, no secret, no action, no checkout of code, event data only through env, no address written.
DEV_SMOKE_WORKFLOW_FILE points the tests at another file (the proof script uses it to show that bad samples fail).
"""
import json
import os
import re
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
        for needle in ("deployment_status.state == 'success'", "deployment.environment == 'Production'", "deployment_status.creator.login == 'vercel[bot]'"):
            self.assertIn(needle, condition)

    def test_w1_s0_03_event_data_reaches_the_shell_only_through_env(self):
        job = workflow()["jobs"]["smoke"]
        env_values = [str(v) for step in job["steps"] for v in (step.get("env") or {}).values()]
        self.assertTrue(any("github.event.deployment_status.environment_url" in v for v in env_values))
        for step in job["steps"]:
            self.assertNotIn("${{", step.get("run", ""), step.get("name"))

    def test_w1_s0_03_it_checks_the_page_the_noindex_header_and_robots_and_the_mock_worker(self):
        run = "\n".join(step.get("run", "") for step in workflow()["jobs"]["smoke"]["steps"])
        for needle in ("--proto '=https'", "--tlsv1.2", "--max-time", "x-robots-tag", "noindex", "robots.txt", "Disallow: /", "mockServiceWorker.js", "<title>"):
            self.assertIn(needle, run, needle)
        self.assertRegex(run, r"https://\*\)|case .* in\s+https://")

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
