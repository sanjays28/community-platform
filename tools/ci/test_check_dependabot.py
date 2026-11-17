"""Tests for tools/ci/check_dependabot.py (W1-S0-03 adds the docker ecosystem). Standard library only. Temporary folders are left in place."""
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_dependabot as chk  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def entry(ecosystem, directory="/", cooldown=7):
    cool = f"    cooldown:\n      default-days: {cooldown}\n" if cooldown else ""
    return f'  - package-ecosystem: "{ecosystem}"\n    directory: "{directory}"\n    schedule:\n      interval: "weekly"\n{cool}'


def config(*entries):
    return "version: 2\nupdates:\n" + "".join(entries)


def run(text):
    path = os.path.join(tempfile.mkdtemp(prefix="w1-s0-03-dependabot-"), "dependabot.yml")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = chk.main(path)
    return code, buffer.getvalue()


ALL = (entry("uv", "/backend"), entry("npm"), entry("github-actions"), entry("docker", "/infra/docker/api"), entry("docker-compose", "/infra/docker"))


class DependabotTests(unittest.TestCase):
    def test_w1_s0_03_a_complete_config_passes(self):
        code, output = run(config(*ALL))
        self.assertEqual(code, 0, output)

    def test_w1_s0_03_each_required_ecosystem_is_needed_including_docker(self):
        for missing in range(len(ALL)):
            kept = [e for i, e in enumerate(ALL) if i != missing]
            code, output = run(config(*kept))
            self.assertEqual(code, 1, missing)
            self.assertIn("no entry for", output)
        code, output = run(config(*ALL[:3]))
        self.assertIn("no entry for docker", output)
        self.assertIn("no entry for docker-compose", output)

    def test_w1_s0_03_the_docker_entry_needs_the_seven_day_cooldown(self):
        for ecosystem, directory in (("docker", "/infra/docker/api"), ("docker-compose", "/infra/docker")):
            others = tuple(e for e in ALL if f'"{ecosystem}"' not in e)
            code, output = run(config(*others, entry(ecosystem, directory, cooldown=3)))
            self.assertEqual(code, 1, output)
            self.assertIn(f"{ecosystem} has no 7-day cooldown", output)
            code, output = run(config(*others, entry(ecosystem, directory, cooldown=0)))
            self.assertEqual(code, 1, output)

    def test_w1_s0_03_a_commented_out_docker_entry_does_not_count(self):
        commented = "".join("#" + line + "\n" for line in entry("docker-compose", "/infra/docker").splitlines())
        code, output = run(config(*ALL[:4]) + commented)
        self.assertEqual(code, 1, output)

    def test_w1_s0_03_the_real_file_covers_the_docker_folder(self):
        path = os.path.join(REPO, ".github", "dependabot.yml")
        text = open(path, encoding="utf-8").read()
        self.assertIn('package-ecosystem: "docker"', text)
        self.assertIn('package-ecosystem: "docker-compose"', text)
        self.assertIn('directory: "/infra/docker/api"', text)
        self.assertIn('directory: "/infra/docker"', text)
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            self.assertEqual(chk.main(path), 0, buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
