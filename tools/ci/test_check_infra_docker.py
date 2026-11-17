"""Tests for tools/ci/check_infra_docker.py (W1-S0-03). Needs pyyaml (the hashed CI tool environment). Temporary folders are left in place.

Bad samples are built at run time from parts, so no secret-looking or insecure value is committed.
"""
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_infra_docker as chk  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
DIGEST = "sha256:" + "a" * 64
DIGEST_B = "sha256:" + "b" * 64

GOOD_COMPOSE = f"""name: platform
services:
  db:
    image: postgres:16.15-trixie@{DIGEST}
    environment:
      POSTGRES_DB: platform
      POSTGRES_PASSWORD: ${{APP_DB_PASSWORD:?set APP_DB_PASSWORD in .env}}
    ports:
      - "127.0.0.1:${{APP_DB_PORT:-5432}}:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
  mail:
    image: axllent/mailpit:v1.33.1@{DIGEST_B}
    ports:
      - "127.0.0.1:8025:8025"
volumes:
  pgdata: {{}}
"""

GOOD_DOCKERFILE = f"""FROM ghcr.io/astral-sh/uv:0.13.7@{DIGEST} AS uv
FROM python:3.13.18-slim-trixie@{DIGEST_B} AS build
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
FROM python:3.13.18-slim-trixie@{DIGEST_B} AS runtime
COPY --from=build /app /app
USER 10001
CMD ["python", "-m", "http.server"]
"""

GOOD_DOCKERIGNORE = ".git\n.env\n.env.*\n!.env.example\nnode_modules\n"


def tree(compose=GOOD_COMPOSE, dockerfile=GOOD_DOCKERFILE, dockerignore=GOOD_DOCKERIGNORE):
    root = tempfile.mkdtemp(prefix="w1-s0-03-infra-")
    os.makedirs(os.path.join(root, "infra", "docker", "api"))
    for rel, text in (("infra/docker/docker-compose.yml", compose), ("infra/docker/api/Dockerfile", dockerfile), (".dockerignore", dockerignore)):
        if text is not None:
            with open(os.path.join(root, rel), "w", encoding="utf-8") as fh:
                fh.write(text)
    return root


def run(root):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = chk.main(["check_infra_docker.py", root])
    return code, buffer.getvalue()


class ComposeTests(unittest.TestCase):
    def bad(self, compose, expect):
        code, output = run(tree(compose=compose))
        self.assertEqual(code, 1, output)
        self.assertIn(expect, output)

    def test_w1_s0_03_a_good_tree_passes(self):
        code, output = run(tree())
        self.assertEqual(code, 0, output)

    def test_w1_s0_03_an_image_without_a_digest_fails(self):
        self.bad(GOOD_COMPOSE.replace(f"@{DIGEST}", ""), "not pinned by digest")

    def test_w1_s0_03_the_latest_tag_or_no_tag_fails(self):
        self.bad(GOOD_COMPOSE.replace("16.15-trixie", "late" + "st"), "latest")
        self.bad(GOOD_COMPOSE.replace("postgres:16.15-trixie", "postgres"), "explicit tag")

    def test_w1_s0_03_a_published_port_must_be_bound_to_loopback(self):
        self.bad(GOOD_COMPOSE.replace('"127.0.0.1:${APP_DB_PORT:-5432}:5432"', '"5432:5432"'), "not bound to 127.0.0.1")
        self.bad(GOOD_COMPOSE.replace('"127.0.0.1:${APP_DB_PORT:-5432}:5432"', '"0.0.0.0:5432:5432"'), "not bound to 127.0.0.1")
        self.bad(GOOD_COMPOSE.replace('"127.0.0.1:${APP_DB_PORT:-5432}:5432"', '"5432"'), "not bound to 127.0.0.1")

    def test_w1_s0_03_a_literal_password_fails(self):
        self.bad(GOOD_COMPOSE.replace("${APP_DB_PASSWORD:?set APP_DB_PASSWORD in .env}", "hunter" + "2"), "must come from the environment")

    def test_w1_s0_03_a_password_reference_must_fail_when_unset(self):
        self.bad(GOOD_COMPOSE.replace("${APP_DB_PASSWORD:?set APP_DB_PASSWORD in .env}", "${APP_DB_PASSWORD}"), "must come from the environment")
        self.bad(GOOD_COMPOSE.replace("${APP_DB_PASSWORD:?set APP_DB_PASSWORD in .env}", "${APP_DB_PASSWORD:-changeme}"), "must come from the environment")

    def test_w1_s0_03_trust_authentication_fails(self):
        self.bad(GOOD_COMPOSE.replace("      POSTGRES_DB: platform\n", "      POSTGRES_DB: platform\n      POSTGRES_HOST_AUTH_METHOD: tr" + "ust\n"), "trust")

    def test_w1_s0_03_privileged_host_namespaces_and_the_docker_socket_fail(self):
        for extra, word in (
            ("    privileged: true\n", "privileged"),
            ("    network_mode: host\n", "host"),
            ("    pid: host\n", "host"),
            ("    volumes:\n      - /var/run/docker.sock:/var/run/docker.sock\n", "docker socket"),
            ("    cap_add:\n      - ALL\n", "cap_add"),
            ("    env_file: .env\n", "env_file"),
        ):
            compose = GOOD_COMPOSE.replace("  mail:\n", "  mail:\n" + extra, 1)  # every extra is a service level key of the mail service
            code, output = run(tree(compose=compose))
            self.assertEqual(code, 1, extra)
            self.assertIn(word, output, extra)

    def test_w1_s0_03_a_host_path_bind_mount_fails(self):
        compose = GOOD_COMPOSE.replace("      - pgdata:/var/lib/postgresql/data", "      - /:/host")
        self.bad(compose, "bind mount")


class DockerfileTests(unittest.TestCase):
    def bad(self, dockerfile, expect):
        code, output = run(tree(dockerfile=dockerfile))
        self.assertEqual(code, 1, output)
        self.assertIn(expect, output)

    def test_w1_s0_03_a_base_image_without_a_digest_fails(self):
        self.bad(GOOD_DOCKERFILE.replace(f"python:3.13.18-slim-trixie@{DIGEST_B} AS runtime", "python:3.13.18-slim-trixie AS runtime"), "not pinned by digest")

    def test_w1_s0_03_an_external_copy_from_image_without_a_digest_fails(self):
        self.bad(GOOD_DOCKERFILE.replace("COPY --from=uv /uv", "COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv"), "not pinned by digest")

    def test_w1_s0_03_the_final_stage_must_not_run_as_root(self):
        self.bad(GOOD_DOCKERFILE.replace("USER 10001\n", ""), "non-root")
        self.bad(GOOD_DOCKERFILE.replace("USER 10001", "USER root"), "non-root")
        self.bad(GOOD_DOCKERFILE.replace("USER 10001", "USER 0"), "non-root")

    def test_w1_s0_03_adding_a_url_or_copying_an_env_file_fails(self):
        self.bad(GOOD_DOCKERFILE.replace("WORKDIR /app", "ADD https://example.invalid/x /x\nWORKDIR /app"), "ADD of a URL")
        self.bad(GOOD_DOCKERFILE.replace("WORKDIR /app", "COPY .env /app/.env\nWORKDIR /app"), ".env")

    def test_w1_s0_03_a_secret_like_env_value_fails(self):
        self.bad(GOOD_DOCKERFILE.replace("WORKDIR /app", "ENV APP_DB_PASSWORD=hunter" + "2\nWORKDIR /app"), "secret")

    def test_w1_s0_03_a_stage_reference_is_not_an_image(self):
        code, output = run(tree())
        self.assertEqual(code, 0, output)


class DockerignoreTests(unittest.TestCase):
    def test_w1_s0_03_a_missing_dockerignore_fails(self):
        code, output = run(tree(dockerignore=None))
        self.assertEqual(code, 1, output)
        self.assertIn(".dockerignore", output)

    def test_w1_s0_03_a_dockerignore_that_does_not_exclude_env_files_fails(self):
        code, output = run(tree(dockerignore=".git\nnode_modules\n"))
        self.assertEqual(code, 1, output)
        self.assertIn(".env", output)


class FailClosedTests(unittest.TestCase):
    def test_w1_s0_03_a_missing_infra_folder_fails_closed(self):
        code, _ = run(tempfile.mkdtemp(prefix="w1-s0-03-empty-"))
        self.assertEqual(code, 2)

    def test_w1_s0_03_an_unparsable_compose_file_fails_closed(self):
        code, _ = run(tree(compose="services: [unclosed\n"))
        self.assertEqual(code, 2)

    def test_w1_s0_03_a_compose_file_with_no_services_fails(self):
        code, output = run(tree(compose="name: platform\n"))
        self.assertEqual(code, 1, output)

    def test_w1_s0_03_no_dockerfile_and_no_compose_means_nothing_was_checked_and_fails(self):
        root = tempfile.mkdtemp(prefix="w1-s0-03-nothing-")
        os.makedirs(os.path.join(root, "infra", "docker"))
        code, _ = run(root)
        self.assertEqual(code, 2)


class RealRepositoryTests(unittest.TestCase):
    def test_w1_s0_03_the_real_repository_passes(self):
        code, output = run(REPO)
        self.assertEqual(code, 0, output)


if __name__ == "__main__":
    unittest.main()
