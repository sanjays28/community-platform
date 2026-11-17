"""Tests for tools/ci/check_dependabot.py (W1-S0-03 adds the docker ecosystem; the chore after it adds the ignore rules).
Standard library only. Temporary folders are left in place."""
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_dependabot as chk  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


MINOR, MAJOR, PATCH = "version-update:semver-minor", "version-update:semver-major", "version-update:semver-patch"


def ignore(*rules, block_style=False):
    """An ignore section. A rule is (dependency name, list of update types or None, extra text such as a versions line)."""
    out = "    ignore:\n"
    for rule in rules:
        name, types = rule[0], rule[1]
        out += f'      - dependency-name: "{name}"\n'
        if len(rule) > 2:
            out += rule[2]
        if types is not None and block_style:
            out += "        update-types:\n" + "".join(f'          - "{u}"\n' for u in types)
        elif types is not None:
            out += "        update-types: [" + ", ".join(f'"{u}"' for u in types) + "]\n"
    return out


PYTHON_RULE = ignore(("python", [MINOR, MAJOR]))
POSTGRES_RULE = ignore(("postgres", [MAJOR]))


def entry(ecosystem, directory="/", cooldown=7, rules=""):
    cool = f"    cooldown:\n      default-days: {cooldown}\n" if cooldown else ""
    return f'  - package-ecosystem: "{ecosystem}"\n    directory: "{directory}"\n    schedule:\n      interval: "weekly"\n{cool}{rules}    open-pull-requests-limit: 3\n'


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


ALL = (
    entry("uv", "/backend"),
    entry("npm"),
    entry("github-actions"),
    entry("docker", "/infra/docker/api", rules=PYTHON_RULE),
    entry("docker-compose", "/infra/docker", rules=POSTGRES_RULE),
)


def with_docker(rules, cooldown=7):
    return config(*ALL[:3], entry("docker", "/infra/docker/api", cooldown=cooldown, rules=rules), ALL[4])


def with_compose(rules, cooldown=7):
    return config(*ALL[:4], entry("docker-compose", "/infra/docker", cooldown=cooldown, rules=rules))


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
        for ecosystem, directory, rules in (("docker", "/infra/docker/api", PYTHON_RULE), ("docker-compose", "/infra/docker", POSTGRES_RULE)):
            others = tuple(e for e in ALL if f'"{ecosystem}"' not in e)
            code, output = run(config(*others, entry(ecosystem, directory, cooldown=3, rules=rules)))
            self.assertEqual(code, 1, output)
            self.assertIn(f"{ecosystem} has no 7-day cooldown", output)
            code, output = run(config(*others, entry(ecosystem, directory, cooldown=0, rules=rules)))
            self.assertEqual(code, 1, output)

    def test_w1_s0_03_a_commented_out_docker_entry_does_not_count(self):
        commented = "".join("#" + line + "\n" for line in entry("docker-compose", "/infra/docker", rules=POSTGRES_RULE).splitlines())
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


class IgnoreRuleTests(unittest.TestCase):
    """The chore that stops Dependabot proposing version jumps we do not want: Python 3.13 and PostgreSQL 16 stay on their line."""

    def test_chore_python_ignore_must_block_minor_and_major_updates(self):
        for types, missing in (([MAJOR], MINOR), ([MINOR], MAJOR), ([], MINOR)):
            code, output = run(with_docker(ignore(("python", types))))
            self.assertEqual(code, 1, types)
            self.assertIn(f"docker ignore rule for python must cover {missing}", output)

    def test_chore_python_ignore_must_not_block_patch_updates(self):
        code, output = run(with_docker(ignore(("python", [MINOR, MAJOR, PATCH]))))
        self.assertEqual(code, 1, output)
        self.assertIn(f"docker ignore rule for python must not cover {PATCH}", output)

    def test_chore_a_missing_python_ignore_fails(self):
        for rules in ("", ignore(("some-other-image", [MAJOR]))):
            code, output = run(with_docker(rules))
            self.assertEqual(code, 1, rules)
            self.assertIn("docker has no ignore rule for python", output)

    def test_chore_postgres_ignore_must_block_major_updates(self):
        for types in ([MINOR], [], [PATCH]):
            code, output = run(with_compose(ignore(("postgres", types))))
            self.assertEqual(code, 1, types)
            self.assertIn(f"docker-compose ignore rule for postgres must cover {MAJOR}", output)

    def test_chore_postgres_ignore_must_not_block_minor_updates_because_those_are_the_fixes_inside_16(self):
        code, output = run(with_compose(ignore(("postgres", [MAJOR, MINOR]))))
        self.assertEqual(code, 1, output)
        self.assertIn(f"docker-compose ignore rule for postgres must not cover {MINOR}", output)
        code, output = run(with_compose(ignore(("postgres", [MAJOR, PATCH]))))
        self.assertEqual(code, 1, output)
        self.assertIn(f"docker-compose ignore rule for postgres must not cover {PATCH}", output)

    def test_chore_a_missing_postgres_ignore_fails(self):
        for rules in ("", ignore(("mailpit", [MAJOR]))):
            code, output = run(with_compose(rules))
            self.assertEqual(code, 1, rules)
            self.assertIn("docker-compose has no ignore rule for postgres", output)

    def test_chore_an_ignore_rule_without_update_types_is_refused_because_it_could_block_security_updates(self):
        for config_text in (with_docker(PYTHON_RULE + ignore(("left-pad", None))[len("    ignore:\n"):]), config(*ALL[:1], entry("npm", rules=ignore(("left-pad", None))), *ALL[2:])):
            code, output = run(config_text)
            self.assertEqual(code, 1, config_text)
            self.assertIn("has no update-types", output)
            self.assertIn("could block security updates", output)

    def test_chore_an_ignore_rule_with_a_version_range_is_refused(self):
        rules = PYTHON_RULE + ignore(("left-pad", [MAJOR], '        versions: [">= 2"]\n'))[len("    ignore:\n"):]
        code, output = run(with_docker(rules))
        self.assertEqual(code, 1, output)
        self.assertIn("ignore rule for left-pad in docker uses versions", output)

    def test_chore_the_cooldown_is_still_required_next_to_the_ignore_rules(self):
        code, output = run(with_docker(PYTHON_RULE, cooldown=0))
        self.assertEqual(code, 1, output)
        self.assertIn("docker has no 7-day cooldown", output)
        code, output = run(with_compose(POSTGRES_RULE, cooldown=3))
        self.assertEqual(code, 1, output)
        self.assertIn("docker-compose has no 7-day cooldown", output)

    def test_chore_a_commented_out_ignore_rule_does_not_count(self):
        commented = "".join("#" + line + "\n" for line in PYTHON_RULE.splitlines())
        code, output = run(with_docker(commented))
        self.assertEqual(code, 1, output)
        self.assertIn("docker has no ignore rule for python", output)

    def test_chore_the_block_style_list_of_update_types_is_understood_too(self):
        code, output = run(config(*ALL[:3], entry("docker", "/infra/docker/api", rules=ignore(("python", [MINOR, MAJOR]), block_style=True)), entry("docker-compose", "/infra/docker", rules=ignore(("postgres", [MAJOR]), block_style=True))))
        self.assertEqual(code, 0, output)

    def test_chore_other_ignore_rules_with_update_types_are_allowed(self):
        npm = entry("npm", rules=ignore(("react", [MAJOR])))
        code, output = run(config(ALL[0], npm, *ALL[2:]))
        self.assertEqual(code, 0, output)

    # Review fixes: the guard must fail closed on every way of writing an ignore rule that it cannot read.
    def test_chore_a_bare_rule_written_in_flow_style_is_refused(self):
        npm = entry("npm", rules='    ignore: [{dependency-name: "*"}]\n')
        code, output = run(config(ALL[0], npm, *ALL[2:]))
        self.assertEqual(code, 1, output)
        self.assertIn("block list", output)

    def test_chore_a_rule_list_at_the_same_indent_as_the_ignore_key_is_refused_not_ignored(self):
        npm = entry("npm", rules='    ignore:\n    - dependency-name: "left-pad"\n')
        code, output = run(config(ALL[0], npm, *ALL[2:]))
        self.assertEqual(code, 1, output)
        self.assertIn("block list", output)

    def test_chore_update_types_written_before_dependency_name_is_refused_not_ignored(self):
        rules = '    ignore:\n      - update-types: ["version-update:semver-major"]\n        dependency-name: "left-pad"\n'
        code, output = run(config(ALL[0], entry("npm", rules=rules), *ALL[2:]))
        self.assertEqual(code, 1, output)
        self.assertIn("block list", output)

    def test_chore_a_comment_after_the_ignore_key_is_fine(self):
        rules = PYTHON_RULE.replace("    ignore:\n", "    ignore:  # keep Python on 3.13\n")
        code, output = run(with_docker(rules))
        self.assertEqual(code, 0, output)

    def test_chore_a_wildcard_dependency_name_is_refused(self):
        for name in ("*", "py*", "?ython"):
            code, output = run(with_docker(PYTHON_RULE + ignore((name, [MAJOR]))[len("    ignore:\n"):]))
            self.assertEqual(code, 1, name)
            self.assertIn(f"ignore rule for {name} in docker uses a wildcard", output)

    def test_chore_no_rule_may_ignore_patch_updates_in_any_ecosystem(self):
        for types in ([PATCH], [MAJOR, PATCH]):
            code, output = run(config(ALL[0], entry("npm", rules=ignore(("left-pad", types))), *ALL[2:]))
            self.assertEqual(code, 1, types)
            self.assertIn(f"ignore rule for left-pad in npm must not cover {PATCH}", output)

    def test_chore_a_quoted_versions_key_is_refused(self):
        rules = PYTHON_RULE + ignore(("left-pad", [MAJOR], '        "versions": [">= 2"]\n'))[len("    ignore:\n"):]
        code, output = run(with_docker(rules))
        self.assertEqual(code, 1, output)
        self.assertIn("uses versions", output)

    def test_chore_a_trailing_comment_is_not_part_of_the_rule(self):
        counted = PYTHON_RULE.replace('update-types: ["version-update:semver-minor", "version-update:semver-major"]', 'update-types: ["version-update:semver-minor"]  # version-update:semver-major')
        code, output = run(with_docker(counted))
        self.assertEqual(code, 1, output)
        self.assertIn(f"docker ignore rule for python must cover {MAJOR}", output)
        harmless = PYTHON_RULE + ignore(("left-pad", [MAJOR], "        # versions: none\n"))[len("    ignore:\n"):]
        code, output = run(with_docker(harmless))
        self.assertEqual(code, 0, output)

    def test_chore_a_comment_line_inside_a_live_rule_does_not_count(self):
        rules = PYTHON_RULE.replace("        update-types", "        # this rule must not cover version-update:semver-patch\n        update-types")
        code, output = run(with_docker(rules))
        self.assertEqual(code, 0, output)

    def test_chore_tabs_are_refused(self):
        code, output = run(with_docker(PYTHON_RULE).replace("      interval", "\t  interval", 1))
        self.assertEqual(code, 1, output)
        self.assertIn("tab", output)

    def test_chore_a_second_ignore_section_in_one_entry_is_refused(self):
        code, output = run(with_docker(PYTHON_RULE + ignore(("left-pad", [MAJOR]))))
        self.assertEqual(code, 1, output)
        self.assertIn("more than one ignore section", output)

    def test_chore_a_key_after_the_ignore_section_is_not_read_as_part_of_the_last_rule(self):
        groups = '    groups:\n      patch-group:\n        update-types:\n          - "patch"\n'
        code, output = run(with_docker(PYTHON_RULE + groups))
        self.assertEqual(code, 0, output)

    def test_chore_an_ecosystem_split_over_two_entries_is_read_as_a_whole(self):
        first = entry("docker", "/infra/docker/api", rules="")
        second = entry("docker", "/infra/docker/other", rules=PYTHON_RULE)
        code, output = run(config(*ALL[:3], first, second, ALL[4]))
        self.assertEqual(code, 0, output)

    def test_chore_an_ecosystem_that_is_not_required_is_still_checked(self):
        for rules in (ignore(("left-pad", None)), ignore(("left-pad", [MAJOR], '        versions: [">= 2"]\n'))):
            pip = entry("pip", "/tools/ci", rules=rules)
            code, output = run(config(*ALL, pip))
            self.assertEqual(code, 1, rules)
            self.assertRegex(output, r"has no update-types|uses versions")
            self.assertIn("in pip", output)

    def test_chore_the_real_file_has_both_ignore_rules_and_passes(self):
        text = open(os.path.join(REPO, ".github", "dependabot.yml"), encoding="utf-8").read()
        code_lines = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
        self.assertIn('dependency-name: "python"', code_lines)
        self.assertIn('dependency-name: "postgres"', code_lines)
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            self.assertEqual(chk.main(os.path.join(REPO, ".github", "dependabot.yml")), 0, buffer.getvalue())

    def test_chore_the_ignore_rules_match_the_repo_pins_python_3_13_and_postgres_16(self):
        # If Python or PostgreSQL is upgraded on purpose, this fails until the ignore rules are changed in the same pull request.
        with open(os.path.join(REPO, "backend", ".python-version"), encoding="utf-8") as fh:
            self.assertEqual(fh.read().strip(), "3.13")
        dockerfile = open(os.path.join(REPO, "infra", "docker", "api", "Dockerfile"), encoding="utf-8").read()
        self.assertEqual(len([line for line in dockerfile.splitlines() if line.startswith("FROM python:3.13.")]), 2)
        compose = open(os.path.join(REPO, "infra", "docker", "docker-compose.yml"), encoding="utf-8").read()
        self.assertIn("image: postgres:16.", compose)


if __name__ == "__main__":
    unittest.main()
