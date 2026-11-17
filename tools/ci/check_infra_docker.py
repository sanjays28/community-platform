#!/usr/bin/env python3
"""Fails if the Docker files under infra/docker could weaken the local or CI environment (W1-S0-03). Standard library plus pyyaml.

Compose files (docker-compose*.yml, compose*.yml anywhere under infra/docker):
  - every image has an explicit tag, never `latest`, and is pinned by digest (`name:tag@sha256:<64 hex>`);
  - every published port is bound to loopback (127.0.0.1 or ::1), so a database is never reachable from the network;
  - a password, secret, token or key variable is never a literal: it must be a required reference `${NAME:?message}`;
  - no trust authentication, no privileged mode, no host namespaces (network, pid, ipc, uts, user), no cap_add,
    no unconfined security options, no env_file, no include or extends (they hide files from this check), no credentials in a
    URL, no secret-like build args, no Docker socket and no bind mount of a host path (only a relative read-only mount is allowed).
Dockerfiles (Dockerfile, Dockerfile.*, *.Dockerfile anywhere under infra/docker):
  - every FROM image and every external `COPY --from=image` is pinned by digest and never `latest`;
  - the final stage sets a non-root USER (not root, not 0);
  - no ADD of a URL, no COPY or ADD of an .env file, no secret-like ENV or ARG with a value (also the old `ENV KEY value` form),
    no ONBUILD, no credentials in a URL.
The repository root must have a .dockerignore that excludes .env files at any depth (**/.env and **/.env.*).

Usage: check_infra_docker.py [ROOT]   (default: the repository root)
Exit codes: 0 = clean, 1 = a problem found, 2 = nothing could be checked (no infra/docker folder, no Docker file, an unparsable
file, or pyyaml missing): fail closed.
"""
import os
import re
import sys

try:
    import yaml
except ImportError:  # fail closed: without a parser nothing can be compared
    print("check_infra_docker: pyyaml is required (the hashed CI tools include it)")
    sys.exit(2)

DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")
SECRET_KEY = re.compile(r"(PASS|PWD|SECRET|TOKEN|API_?KEY|PRIVATE_?KEY|CREDENTIAL)", re.IGNORECASE)
REQUIRED_REF = re.compile(r"^\$\{[A-Za-z_][A-Za-z0-9_]*:\?[^}]*\}$")
HOST_NAMESPACES = ("network_mode", "pid", "ipc", "uts", "userns_mode")
ENV_FILE_ARG = re.compile(r"(^|[\s/])\.env(\.(?!example\b)[A-Za-z0-9_.-]*)?(\s|$)")
LOOPBACK = ("127.0.0.1", "::1", "[::1]")
NESTED_ENV_PLAIN = re.compile(r"^\*\*/\.env(\*)?$")
NESTED_ENV_VARIANTS = re.compile(r"^\*\*/\.env(\.\*|\*)$")
URL_CREDENTIALS = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*://[^/\s@\"']+@")  # any user info, with or without a password (a bare token counts)


def check_image(reference, where, problems):
    if "${" in reference:
        problems.append(f"{where}: image reference {reference!r} is a variable, so its pin cannot be checked")
        return
    name, _, digest = reference.partition("@")
    tail = name.rsplit("/", 1)[-1]
    tag = tail.split(":", 1)[1] if ":" in tail else ""
    if not tag:
        problems.append(f"{where}: {reference!r} has no explicit tag")
    elif tag.lower() == "latest":
        problems.append(f"{where}: {reference!r} uses the latest tag")
    if not DIGEST.match(digest):
        problems.append(f"{where}: {reference!r} is not pinned by digest (name:tag@sha256:...)")


def env_pairs(environment):
    """(key, value) pairs of an environment or build args given as a mapping or as a list of KEY=VALUE strings."""
    if isinstance(environment, list):
        return [tuple(str(item).split("=", 1)) if "=" in str(item) else (str(item), "") for item in environment]
    if isinstance(environment, dict):
        return [(str(k), "" if v is None else str(v)) for k, v in environment.items()]
    return []


def strings_in(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for value in node.values():
            yield from strings_in(value)
    elif isinstance(node, list):
        for value in node:
            yield from strings_in(value)


def check_compose_service(name, service, problems):
    where = f"compose service {name}"
    if not isinstance(service, dict):
        problems.append(f"{where}: not a mapping")
        return
    image = service.get("image")
    if isinstance(image, str):
        check_image(image, where, problems)
    elif "build" not in service:
        problems.append(f"{where}: has neither an image nor a build")
    for port in service.get("ports") or []:
        if isinstance(port, dict):
            host_ip = str(port.get("host_ip", ""))
            ok = host_ip in LOOPBACK
        else:
            text = str(port).strip()
            ok = any(text.startswith(prefix + ":") for prefix in LOOPBACK)
        if not ok:
            problems.append(f"{where}: published port {port!r} is not bound to 127.0.0.1")
    build = service.get("build")
    pairs = env_pairs(service.get("environment")) + (env_pairs(build.get("args")) if isinstance(build, dict) else [])
    for key, value in pairs:
        if SECRET_KEY.search(key) and not REQUIRED_REF.match(value):
            problems.append(f"{where}: {key} must come from the environment as ${{NAME:?message}}, never a literal or a default")
        if key == "POSTGRES_HOST_AUTH_METHOD" and value.strip().lower() == "trust":
            problems.append(f"{where}: trust authentication is not allowed")
    if service.get("privileged") is True:
        problems.append(f"{where}: privileged mode is not allowed")
    for key in HOST_NAMESPACES:
        if str(service.get(key, "")).strip().lower() == "host":
            problems.append(f"{where}: {key}: host shares a host namespace")
    if service.get("cap_add"):
        problems.append(f"{where}: cap_add is not allowed")
    for option in service.get("security_opt") or []:
        if "unconfined" in str(option):
            problems.append(f"{where}: security option {option!r} turns a protection off")
    if "extends" in service:
        problems.append(f"{where}: extends is not allowed (it pulls in settings from a file this check does not read)")
    if any(URL_CREDENTIALS.search(text) for text in strings_in(service)):
        problems.append(f"{where}: credentials in a URL are not allowed")
    if "env_file" in service:
        problems.append(f"{where}: env_file is not allowed (values come from named variables)")
    for volume in service.get("volumes") or []:
        if isinstance(volume, dict):
            source, kind, read_only = str(volume.get("source", "")), str(volume.get("type", "")), bool(volume.get("read_only"))
        else:
            parts = str(volume).split(":")
            source = parts[0]
            kind = "bind" if source.startswith(("/", ".", "~")) else "volume"
            read_only = "ro" in parts[2:]
        if "docker.sock" in source:
            problems.append(f"{where}: the docker socket is mounted")
        elif kind == "bind":
            relative = source.startswith("./") or source.startswith("../")
            if not (relative and read_only):
                problems.append(f"{where}: bind mount of {source!r} (only a relative read-only mount is allowed)")


def check_compose(path, problems):
    try:
        with open(path, encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
    except (OSError, yaml.YAMLError) as exc:
        print(f"check_infra_docker: cannot read {path} ({type(exc).__name__})")
        return False
    if isinstance(data, dict) and "include" in data:
        problems.append(f"{os.path.basename(path)}: include is not allowed (it pulls in files this check does not read)")
    services = data.get("services") if isinstance(data, dict) else None
    if not isinstance(services, dict) or not services:
        problems.append(f"{os.path.basename(path)}: no services")
        return True
    for name, service in services.items():
        check_compose_service(name, service, problems)
    return True


def logical_lines(text):
    """Dockerfile instructions with line continuations joined and comments removed."""
    joined, current = [], ""
    for raw in text.splitlines():
        line = raw.strip()
        if not current and (not line or line.startswith("#")):
            continue
        if line.endswith("\\"):
            current += line[:-1] + " "
            continue
        joined.append((current + line).strip())
        current = ""
    if current.strip():
        joined.append(current.strip())
    return joined


def check_dockerfile(path, problems):
    try:
        with open(path, encoding="utf-8") as fh:
            lines = logical_lines(fh.read())
    except OSError as exc:
        print(f"check_infra_docker: cannot read {path} ({type(exc).__name__})")
        return False
    where = os.path.basename(path)
    stages, final_user, final_seen = set(), None, False
    for line in lines:
        keyword, _, rest = line.partition(" ")
        keyword = keyword.upper()
        if URL_CREDENTIALS.search(line):
            problems.append(f"{where}: credentials in a URL are not allowed")
        if keyword == "ONBUILD":
            problems.append(f"{where}: ONBUILD is not allowed (it hides instructions from this check)")
        if keyword == "FROM":
            words = [w for w in rest.split() if not w.startswith("--")]
            image = words[0] if words else ""
            if image.lower() != "scratch" and image.lower() not in stages:
                check_image(image, f"{where}: FROM", problems)
            if len(words) >= 3 and words[1].upper() == "AS":
                stages.add(words[2].lower())
            final_user, final_seen = None, True  # a new stage starts: only the last stage's user counts
        elif keyword in ("COPY", "ADD"):
            for word in rest.split():
                if word.startswith("--from="):
                    source = word.split("=", 1)[1]
                    if source.lower() not in stages and not source.isdigit():
                        check_image(source, f"{where}: COPY --from", problems)
            args = [w for w in rest.split() if not w.startswith("--")]
            if keyword == "ADD" and any(a.lower().startswith(("http://", "https://")) for a in args):
                problems.append(f"{where}: ADD of a URL is not allowed (download in a pinned, verified step instead)")
            if any(ENV_FILE_ARG.search(" " + a + " ") for a in args):
                problems.append(f"{where}: {keyword} copies an .env file into the image")
        elif keyword in ("ENV", "ARG"):
            pairs = re.findall(r"([A-Za-z_][A-Za-z0-9_]*)=(\S+)", rest)
            first = rest.split(None, 1)
            if keyword == "ENV" and len(first) == 2 and "=" not in first[0]:
                pairs = [(first[0], first[1].strip())]  # the old form: ENV KEY value
            for pair in pairs:
                if SECRET_KEY.search(pair[0]) and pair[1] not in ('""', "''"):
                    problems.append(f"{where}: {keyword} {pair[0]} sets a secret-like value in the image")
        elif keyword == "USER":
            final_user = rest.strip().split(":", 1)[0].strip().strip('"').lower()
    if not final_seen:
        problems.append(f"{where}: no FROM instruction")
    elif final_user in (None, "", "root", "0"):
        problems.append(f"{where}: the final stage must run as a non-root USER")
    return True


def check_dockerignore(root, problems):
    path = os.path.join(root, ".dockerignore")
    try:
        with open(path, encoding="utf-8") as fh:
            lines = [line.strip() for line in fh if line.strip() and not line.strip().startswith("#")]
    except OSError:
        problems.append(".dockerignore is missing at the repository root, so a build could send .env files to the builder")
        return
    # A pattern without **/ matches only at the context root, so nested files (backend/app/.env, config/.env) would still be copied.
    if not (any(NESTED_ENV_PLAIN.match(line) for line in lines) and any(NESTED_ENV_VARIANTS.match(line) for line in lines)):
        problems.append(".dockerignore does not exclude nested .env files from the build context (use **/.env, **/.env.* and !**/.env.example)")


def main(argv):
    root = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    folder = os.path.join(root, "infra", "docker")
    if not os.path.isdir(folder):
        print(f"check_infra_docker: {folder} is not a folder")
        return 2
    compose_files, docker_files = [], []
    for current, _, names in sorted(os.walk(folder)):
        for name in sorted(names):
            lower = name.lower()
            if re.match(r"^(docker-)?compose.*\.ya?ml$", lower):
                compose_files.append(os.path.join(current, name))
            elif lower == "dockerfile" or lower.startswith("dockerfile.") or lower.endswith(".dockerfile"):
                docker_files.append(os.path.join(current, name))
    if not compose_files and not docker_files:
        print("check_infra_docker: no compose file and no Dockerfile found, so nothing was checked")
        return 2
    problems = []
    for path in compose_files:
        if not check_compose(path, problems):
            return 2
    for path in docker_files:
        if not check_dockerfile(path, problems):
            return 2
    check_dockerignore(root, problems)
    for line in problems:
        print(line)
    if problems:
        print(f"{len(problems)} problem(s) in the Docker files")
        return 1
    print(f"Docker files are clean ({len(compose_files)} compose, {len(docker_files)} Dockerfile)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
