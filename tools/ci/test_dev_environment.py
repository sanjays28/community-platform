"""Structure tests of the local services and the API image (W1-S0-03). Needs pyyaml (the hashed CI tool environment).

They pin the facts the plan promised: only PostgreSQL 16 and Mailpit, loopback ports, a clearly marked local superuser, names
only in .env.example, make targets that never delete data, and an image that runs as a non-root user with no secret inside.
"""
import os
import re
import unittest

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))


def read(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8") as fh:
        return fh.read()


def compose():
    return yaml.safe_load(read("infra", "docker", "docker-compose.yml"))


class ComposeFileTests(unittest.TestCase):
    def test_w1_s0_03_only_postgres_16_and_mailpit_run_locally(self):
        services = compose()["services"]
        self.assertEqual(set(services), {"db", "mail"})
        self.assertTrue(services["db"]["image"].startswith("postgres:16."))
        self.assertTrue(services["mail"]["image"].startswith("axllent/mailpit:v"))

    def test_w1_s0_03_the_local_superuser_is_marked_and_the_app_is_told_never_to_use_it(self):
        text = read("infra", "docker", "docker-compose.yml")
        db_env = compose()["services"]["db"]["environment"]
        self.assertIn("superuser", db_env["POSTGRES_USER"])
        self.assertIn("LOCAL ONLY", text)
        self.assertIn("never connect", text)
        self.assertIn("ADR-0008", text)

    def test_w1_s0_03_every_service_has_a_health_check_and_the_database_a_named_volume(self):
        data = compose()
        for name, service in data["services"].items():
            self.assertIn("healthcheck", service, name)
        self.assertTrue(any(v.startswith("pgdata:") for v in data["services"]["db"]["volumes"]))
        self.assertIn("pgdata", data["volumes"])

    def test_w1_s0_03_the_database_health_check_uses_tcp_so_it_waits_for_the_real_server_not_the_init_one(self):
        command = " ".join(compose()["services"]["db"]["healthcheck"]["test"])
        self.assertIn("pg_isready -h 127.0.0.1", command)

    def test_w1_s0_03_the_comment_about_dependabot_says_never_younger_than_seven_days(self):
        text = read("infra", "docker", "docker-compose.yml")
        self.assertIn("never younger than 7 days", text)
        self.assertNotIn("never older", text)

    def test_w1_s0_03_variables_use_the_app_prefix(self):
        text = read("infra", "docker", "docker-compose.yml")
        for name in re.findall(r"\$\{([A-Za-z_][A-Za-z0-9_]*)", text):
            self.assertTrue(name.startswith("APP_"), name)

    def test_w1_s0_03_no_product_name_domain_or_url_is_written(self):
        text = read("infra", "docker", "docker-compose.yml") + read("infra", "docker", "api", "Dockerfile")
        self.assertNotRegex(text, r"https?://(?!127\.0\.0\.1)")  # only the loopback health check URL may appear
        self.assertNotRegex(text, r"vercel")


class EnvExampleTests(unittest.TestCase):
    def test_w1_s0_03_env_example_holds_names_only_with_the_app_prefix(self):
        values = {}
        for line in read(".env.example").splitlines():
            if line.strip() and not line.lstrip().startswith("#"):
                key, _, value = line.partition("=")
                values[key.strip()] = value.strip()
        for key in ("APP_DB_PASSWORD", "APP_DB_PORT", "APP_MAIL_SMTP_PORT", "APP_MAIL_UI_PORT"):
            self.assertIn(key, values)
        self.assertTrue(all(k.startswith("APP_") for k in values))
        self.assertEqual(values["APP_DB_PASSWORD"], "")  # a password is never written, even as an example

    def test_w1_s0_03_env_files_stay_ignored_by_git_and_by_docker(self):
        git = read(".gitignore")
        self.assertIn(".env", git)
        self.assertIn("!.env.example", git)
        lines = [line.strip() for line in read(".dockerignore").splitlines()]
        for needed in (".env", ".env.*", "!.env.example", "**/.env", "**/.env.*", "!**/.env.example"):
            self.assertIn(needed, lines, needed)


class YamlFilesTests(unittest.TestCase):
    def test_w1_s0_03_the_workflows_dependabot_and_compose_files_are_valid_yaml_with_their_jobs(self):
        for rel in ((".github", "workflows", "ci.yml"), (".github", "workflows", "dev-smoke.yml"), (".github", "workflows", "docs.yml"), (".github", "workflows", "security.yml"),
                    (".github", "dependabot.yml"), ("infra", "docker", "docker-compose.yml")):
            data = yaml.safe_load(read(*rel))
            self.assertIsInstance(data, dict, rel)
        ci = yaml.safe_load(read(".github", "workflows", "ci.yml"))
        self.assertIn("api-image", ci["jobs"])
        self.assertEqual(set(ci["jobs"]["ci-gate"]["needs"]), set(ci["jobs"]) - {"ci-gate"})


class MakefileTests(unittest.TestCase):
    def target(self, name):
        match = re.search(rf"(?m)^{re.escape(name)}:[^\n]*\n((?:\t[^\n]*(?:\n|$))+)", read("Makefile"))
        self.assertIsNotNone(match, name)
        return match.group(1)

    def test_w1_s0_03_services_targets_exist_and_are_phony(self):
        first = [line for line in read("Makefile").splitlines() if line.startswith(".PHONY")][0]
        for name in ("services-up", "services-down", "services-status"):
            self.assertIn(name, first)

    def test_w1_s0_03_services_up_reads_env_and_waits_for_health(self):
        body = self.target("services-up")
        self.assertIn("docker compose --env-file .env -f infra/docker/docker-compose.yml up -d --wait", body)

    def test_w1_s0_03_services_down_never_deletes_the_data_volume(self):
        body = self.target("services-down")
        self.assertIn("docker compose --env-file .env -f infra/docker/docker-compose.yml down", body)
        self.assertNotRegex(body, r"(\s-v\b|--volumes|\brm\b)")

    def test_w1_s0_03_make_dev_still_needs_no_docker(self):
        body = self.target("dev")
        self.assertNotIn("docker", body)


class ApiImageTests(unittest.TestCase):
    def test_w1_s0_03_the_image_runs_the_app_as_non_root_with_a_health_check_and_no_reload(self):
        text = read("infra", "docker", "api", "Dockerfile")
        self.assertRegex(text, r"(?m)^USER \d+")
        self.assertIn("HEALTHCHECK", text)
        self.assertIn("app.main:app", text)
        self.assertNotIn("--reload", text)
        self.assertIn("APP_CONFIG_DIR", text)

    def test_w1_s0_03_the_image_installs_only_locked_production_dependencies(self):
        text = read("infra", "docker", "api", "Dockerfile")
        self.assertIn("uv sync --locked --no-dev", text)

    def test_w1_s0_03_the_build_context_leaves_out_secrets_docs_and_the_web_app(self):
        ignore = read(".dockerignore").splitlines()
        for needed in (".git", "node_modules", "docs", "web"):
            self.assertTrue(any(line.strip().rstrip("/") == needed for line in ignore), needed)


if __name__ == "__main__":
    unittest.main()
