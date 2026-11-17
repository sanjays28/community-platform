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

GOOD_DOCKERIGNORE = ".git\n**/.env\n**/.env.*\n!**/.env.example\nnode_modules\n"


def tree(compose=GOOD_COMPOSE, dockerfile=GOOD_DOCKERFILE, dockerignore=GOOD_DOCKERIGNORE):
    root = tempfile.mkdtemp(prefix="w1-s0-03-infra-")
    os.makedirs(os.path.join(root, "infra", "docker", "api"))
    for rel, text in (("infra/docker/docker-compose.yml", compose), ("infra/docker/api/Dockerfile", dockerfile), (".dockerignore", dockerignore)):
        if text is not None:
            with open(os.path.join(root, rel), "w", encoding="utf-8") as fh:
                fh.write(text)
    return root


def tree_files(files):
    """A tree with exactly these files (relative path -> text), for file name and layout cases."""
    root = tempfile.mkdtemp(prefix="w1-s0-03-infra-files-")
    for rel, text in files.items():
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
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

    def test_w1_s0_03_review_each_host_namespace_and_unconfined_option_fails(self):
        for extra, word in (("    ipc: host\n", "ipc"), ("    uts: host\n", "uts"), ("    userns_mode: host\n", "userns_mode"), ("    security_opt:\n      - seccomp=unconfined\n", "unconfined")):
            compose = GOOD_COMPOSE.replace("  mail:\n", "  mail:\n" + extra, 1)
            code, output = run(tree(compose=compose))
            self.assertEqual(code, 1, extra)
            self.assertIn(word, output, extra)

    def test_w1_s0_03_review_a_literal_password_in_list_form_environment_fails(self):
        compose = GOOD_COMPOSE.replace("    environment:\n      POSTGRES_DB: platform\n      POSTGRES_PASSWORD: ${APP_DB_PASSWORD:?set APP_DB_PASSWORD in .env}\n", "    environment:\n      - POSTGRES_DB=platform\n      - POSTGRES_PASSWORD=hunter" + "2\n")
        code, output = run(tree(compose=compose))
        self.assertEqual(code, 1, output)
        self.assertIn("must come from the environment", output)

    def test_w1_s0_03_review_long_form_ports_must_use_a_loopback_host_ip(self):
        bad = GOOD_COMPOSE.replace('      - "127.0.0.1:8025:8025"\n', "      - target: 8025\n        published: 8025\n")
        code, output = run(tree(compose=bad))
        self.assertEqual(code, 1, output)
        good = GOOD_COMPOSE.replace('      - "127.0.0.1:8025:8025"\n', "      - target: 8025\n        published: 8025\n        host_ip: 127.0.0.1\n")
        code, output = run(tree(compose=good))
        self.assertEqual(code, 0, output)

    def test_w1_s0_03_review_a_short_or_malformed_digest_fails_and_a_variable_image_is_refused(self):
        self.bad(GOOD_COMPOSE.replace(DIGEST, "sha256:abc"), "not pinned by digest")
        self.bad(GOOD_COMPOSE.replace("postgres:16.15-trixie@" + DIGEST, "${DB_IMAGE}"), "is a variable")

    def test_w1_s0_03_review_a_service_needs_an_image_or_a_build(self):
        self.bad(GOOD_COMPOSE.replace("  mail:\n    image: axllent/mailpit:v1.33.1@" + DIGEST_B + "\n", "  mail:\n    restart: no\n"), "neither an image nor a build")

    def test_w1_s0_03_review_a_relative_read_only_mount_is_allowed_and_read_write_is_not(self):
        ok = GOOD_COMPOSE.replace("      - pgdata:/var/lib/postgresql/data", "      - pgdata:/var/lib/postgresql/data\n      - ./init:/docker-entrypoint-initdb.d:ro")
        code, output = run(tree(compose=ok))
        self.assertEqual(code, 0, output)
        bad = GOOD_COMPOSE.replace("      - pgdata:/var/lib/postgresql/data", "      - pgdata:/var/lib/postgresql/data\n      - ./init:/docker-entrypoint-initdb.d")
        self.bad(bad, "bind mount")

    def test_w1_s0_03_review_include_and_extends_are_refused_because_they_hide_files_from_the_check(self):
        self.bad("include:\n  - other.yml\n" + GOOD_COMPOSE, "include")
        self.bad(GOOD_COMPOSE.replace("  mail:\n", "  mail:\n    extends:\n      file: other.yml\n      service: mail\n", 1), "extends")

    def test_w1_s0_03_review_credentials_in_a_url_and_secret_build_args_fail(self):
        self.bad(GOOD_COMPOSE.replace("  mail:\n", "  mail:\n    command: [\"run\", \"postgres://app:hunter" + "2@db/platform\"]\n", 1), "credentials in a URL")
        build = GOOD_COMPOSE.replace("    image: axllent/mailpit:v1.33.1@" + DIGEST_B + "\n", "    build:\n      context: .\n      args:\n        API_TOKEN: abc" + "123\n")
        self.bad(build, "must come from the environment")

    def test_w1_s0_03_review2_more_secret_key_names_and_token_only_urls_fail(self):
        for key in ("DB_PASS", "DB_PWD", "API_CREDENTIAL", "SERVICE_PASSPHRASE"):
            compose = GOOD_COMPOSE.replace("      POSTGRES_DB: platform\n", f"      POSTGRES_DB: platform\n      {key}: abc" + "123\n")
            code, output = run(tree(compose=compose))
            self.assertEqual(code, 1, key)
            self.assertIn("must come from the environment", output, key)
        for url in ("https://ghp_abcdef" + "@github.example/a/b", "postgres://app" + "@db/platform"):
            self.bad(GOOD_COMPOSE.replace("  mail:\n", "  mail:\n    command: [\"run\", \"" + url + "\"]\n", 1), "credentials in a URL")

    def test_w1_s0_03_review_compose_and_dockerfile_names_in_any_folder_are_found(self):
        for compose_name in ("compose.yaml", "docker-compose.prod.yml", "sub/compose.yml"):
            root = tree_files({f"infra/docker/{compose_name}": GOOD_COMPOSE.replace(DIGEST, "sha256:" + "c" * 63), ".dockerignore": GOOD_DOCKERIGNORE})
            code, output = run(root)
            self.assertEqual(code, 1, compose_name)
            self.assertIn("not pinned by digest", output, compose_name)
        for docker_name in ("x.Dockerfile", "Dockerfile.api", "api/Dockerfile", "Dockerfile"):
            root = tree_files({f"infra/docker/{docker_name}": GOOD_DOCKERFILE.replace("USER 10001\n", ""), ".dockerignore": GOOD_DOCKERIGNORE})
            code, output = run(root)
            self.assertEqual(code, 1, docker_name)
            self.assertIn("non-root", output, docker_name)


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

    def test_w1_s0_03_a_stage_name_or_number_is_not_mistaken_for_an_image(self):
        dockerfile = GOOD_DOCKERFILE.replace("COPY --from=build /app /app", "COPY --from=build /app /app\nCOPY --from=0 /uv /uv2").replace(
            "FROM python:3.13.18-slim-trixie@" + DIGEST_B + " AS runtime", "FROM build AS runtime"
        )
        code, output = run(tree(dockerfile=dockerfile))
        self.assertEqual(code, 0, output)
        self.assertNotIn("not pinned", output)

    def test_w1_s0_03_review_a_user_set_only_in_an_earlier_stage_does_not_count(self):
        dockerfile = GOOD_DOCKERFILE.replace("WORKDIR /app\n", "WORKDIR /app\nUSER 10001\n", 1).replace("USER 10001\nCMD", "CMD")
        self.assertEqual(dockerfile.count("USER 10001"), 1)
        self.bad(dockerfile, "non-root")

    def test_w1_s0_03_review_the_legacy_env_form_args_onbuild_and_url_credentials_are_checked(self):
        self.bad(GOOD_DOCKERFILE.replace("WORKDIR /app", "ENV DB_PASSWORD hunter" + "2\nWORKDIR /app"), "secret")
        self.bad(GOOD_DOCKERFILE.replace("WORKDIR /app", "ARG API_TOKEN=abc" + "123\nWORKDIR /app"), "secret")
        self.bad(GOOD_DOCKERFILE.replace("WORKDIR /app", "ONBUILD RUN echo hi\nWORKDIR /app"), "ONBUILD")
        self.bad(GOOD_DOCKERFILE.replace("WORKDIR /app", "RUN git clone https://user:pw" + "@example.invalid/r.git\nWORKDIR /app"), "credentials in a URL")

    def test_w1_s0_03_review2_dockerfile_pass_and_token_only_url_fail(self):
        self.bad(GOOD_DOCKERFILE.replace("WORKDIR /app", "ENV DB_PASS hunter" + "2\nWORKDIR /app"), "secret")
        self.bad(GOOD_DOCKERFILE.replace("WORKDIR /app", "RUN git clone https://ghp_abcdef" + "@github.example/a/b\nWORKDIR /app"), "credentials in a URL")

    def test_w1_s0_03_review_a_variable_base_image_is_refused(self):
        self.bad(GOOD_DOCKERFILE.replace("FROM python:3.13.18-slim-trixie@" + DIGEST_B + " AS build", "FROM ${BASE} AS build"), "is a variable")


class DockerignoreTests(unittest.TestCase):
    def test_w1_s0_03_a_missing_dockerignore_fails(self):
        code, output = run(tree(dockerignore=None))
        self.assertEqual(code, 1, output)
        self.assertIn(".dockerignore", output)

    def test_w1_s0_03_a_dockerignore_that_does_not_exclude_env_files_fails(self):
        code, output = run(tree(dockerignore=".git\nnode_modules\n"))
        self.assertEqual(code, 1, output)
        self.assertIn(".env", output)

    def test_w1_s0_03_review_root_only_env_patterns_are_not_enough_because_nested_files_would_be_copied(self):
        code, output = run(tree(dockerignore=".git\n.env\n.env.*\n!.env.example\n"))
        self.assertEqual(code, 1, output)
        self.assertIn("nested", output)

    def test_w1_s0_03_review_the_nested_patterns_pass(self):
        code, output = run(tree(dockerignore="**/.env\n**/.env.*\n!**/.env.example\n"))
        self.assertEqual(code, 0, output)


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
