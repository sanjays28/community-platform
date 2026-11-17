#!/usr/bin/env python3
"""Fails if demo fixtures could hold real data, or if the generator could read the clock (W1-S0-05). Standard library only.

Two checks:

  check_fixtures_fiction.py [FIXTURES_DIR]       (default: packages/api-mocks/fixtures)
      Every string in every .json file under the folder must be impossible to be real:
        - a field with "phone" in its name is `+91` followed by a number that starts with 0 (Indian numbers never do);
          a real-form mobile number (6 to 9, then nine digits) anywhere fails;
        - an email is `name@example.invalid` (a guaranteed non-resolving name); any other address fails;
        - a run of ten or more digits (Aadhaar-like or account numbers) fails, except the marked statement reference
          `000000` plus six digits and the impossible phone form; UUIDs are exempt;
        - an IFSC code starts ZZZZ, a PAN has Z as its fourth letter, a GSTIN starts with 00 (all impossible);
        - a web address or domain outside the reserved names (example.com, .net, .org, and the .invalid, .test, .example and
          .localhost endings) fails;
        - a token-like string (24 or more letters and digits with no space, not a UUID, or a known key prefix) fails;
        - a person's name must be a given name plus a family name from the committed fiction-allowlist.json; every other person
          name field (tickets, journal, expenses) must be a person of that society's people.json, a vendor, or "System", "Payment gateway"
          or the placeholder "UNKNOWN PAYER".
      Every data file must be an envelope with "society_id" and "items". The allow list, the manifest and unreadable files are
      handled as follows: a missing allow list or an unparsable file fails closed (exit 2).

  check_fixtures_fiction.py --source-dir DIR
      The generator source (.ts) must never read the clock or an unseeded random source: the Date object, Intl, toLocale*, performance.*, randomBytes, randomUUID, randomInt, getRandomValues, hrtime, process.env, globalThis, require(), Math.random
      (also with spaces, line breaks or bracket access) and any import of crypto outside write.ts (comments are ignored).

Exit codes: 0 = clean, 1 = a problem found, 2 = a folder or file that cannot be read (fail closed).
"""
import json
import os
import re
import sys
import unicodedata

SKIP_FILES = {"fiction-allowlist.json", "manifest.json"}
NAME_KEYS = {
    "full_name", "owner_name", "billing_contact_name", "billing_party_name", "raised_by_name", "person_name",
    "created_by_name", "approved_by_name", "verified_by_name", "approver_name", "actor_name", "accepted_by_name",
    "confirmed_by_name", "assignee_name", "posted_by_name", "display_name", "payer_name", "vendor_name", "upi_payee_name",
}
PINCODE_KEYS = {"pincode", "pin_code", "postal_code"}
SYSTEM_NAMES = {"System", "Payment gateway", "UNKNOWN PAYER"}  # "UNKNOWN PAYER" is the placeholder of a bank credit nobody has identified

PHONE_OK = re.compile(r"^\+910\d{9}$")
REAL_MOBILE = re.compile(r"(?<!\d)(?:\+?91[ -]?)?[6-9]\d{9}(?!\d)")
EMAIL = re.compile(r"[^\s@,;<>]+@[^\s@,;<>]+")
EMAIL_OK = re.compile(r"^[A-Za-z0-9._+-]+@example\.invalid$")
UUID = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
DIGIT_RUN = re.compile(r"[0-9](?:[0-9 -]|(?<=[0-9]{3})\.(?=[0-9]{3}))*[0-9]")  # a dot joins only groups of three or more digits, so 4350.00 1450.00 is money, 98765.43210 is a number
UTR_OK = re.compile(r"^000000\d{6}$")
IFSC = re.compile(r"\b[A-Za-z]{4}0[A-Za-z0-9]{6}\b")
PAN = re.compile(r"\b[A-Za-z]{5}\d{4}[A-Za-z]\b")
GSTIN = re.compile(r"\b\d{2}[A-Za-z]{5}\d{4}[A-Za-z][0-9A-Za-z][Zz][0-9A-Za-z]\b")
URL = re.compile(r"https?://([^/\s:]+)", re.IGNORECASE)
DOMAIN = re.compile(r"\b((?:[a-z0-9][a-z0-9-]*\.)+(?:com|in|org|net|co|io|app|dev|gov|edu|info|biz|ai|me|xyz|ly|us|uk|tv|cc|ws|gg|page|link|site|online|store|tech|cloud|shop|club))\b", re.IGNORECASE)
RESERVED_HOST = re.compile(r"(^|\.)(example\.(com|net|org)|[a-z0-9-]+\.invalid|[a-z0-9-]+\.test|[a-z0-9-]+\.example|localhost)$", re.IGNORECASE)
TOKEN = re.compile(r"^[A-Za-z0-9+/_=-]{24,}$")
KEY_PREFIX = re.compile(r"\b(?:ghp_|gho_|github_pat_|sk-[A-Za-z0-9]|AKIA[0-9A-Z]{8}|xox[baprs]-)")
FORBIDDEN_CALLS = re.compile(
    r"\bMath\s*\.\s*random\b|\bMath\b(?!\s*\.\s*[A-Za-z]+\s*\()|\burandom\b|\bDate\b|\bIntl\b|\.\s*toLocale\w*|\bperformance\s*\.|\brandom(?:Bytes|UUID|Int)\b|\bgetRandomValues\b"
    r"|\bhrtime\b|\bprocess\s*(?:\.\s*env\b|\[)|\bglobalThis\b|\brequire\s*\("
)
SCRIPT_SUFFIXES = (".ts", ".mts", ".cts", ".js", ".mjs", ".cjs")
CRYPTO_IMPORT = re.compile(r"""["'](?:node:)?crypto["']""")
CRYPTO_ALLOWED_IN = {"write.ts"}  # the manifest hash (createHash) is the only use


class Unreadable(Exception):
    pass


def host_ok(host):
    return bool(RESERVED_HOST.search(host))


def check_string(value, key, where, problems):
    if UUID.match(value):
        return
    if any(unicodedata.category(ch) == "Nd" and not ch.isascii() for ch in value):
        problems.append(f"{where}: non-ASCII digits are not allowed (they can hide a phone or account number)")
    value = unicodedata.normalize("NFKC", value)
    if "phone" in key.lower() and value != "" and not PHONE_OK.match(value):
        problems.append(f"{where}: phone is not the impossible form +91 followed by a number starting with 0")
    elif REAL_MOBILE.search(value) and not PHONE_OK.match(value):
        problems.append(f"{where}: contains a real-form mobile phone number")
    for token in EMAIL.findall(value):
        if not EMAIL_OK.match(token):
            problems.append(f"{where}: email outside the reserved domain example.invalid")
    for run in DIGIT_RUN.findall(value):
        digits = re.sub(r"\D", "", run)
        if len(digits) >= 10 and not UTR_OK.match(digits) and not (PHONE_OK.match(value) and digits in value):
            problems.append(f"{where}: a run of {len(digits)} digits (an Aadhaar-like or account number) is not allowed")
    for match in IFSC.findall(value):
        if not match.upper().startswith("ZZZZ"):
            problems.append(f"{where}: ifsc code that is not the impossible form ZZZZ0xxxxxx")
    for match in PAN.findall(value):
        if match[3].upper() != "Z":
            problems.append(f"{where}: pan that is not the impossible form (fourth letter Z)")
    for match in GSTIN.findall(value):
        if not match.startswith("00"):
            problems.append(f"{where}: gstin that is not the impossible form (state code 00)")
    if key.lower() in PINCODE_KEYS and value != "000000":
        problems.append(f"{where}: pincode that is not the impossible form 000000")
    if key.lower() in {"ifsc", "pan", "gstin"} and value:
        ok = {"ifsc": value.upper().startswith("ZZZZ0"), "pan": len(value) == 10 and value[3].upper() == "Z", "gstin": value.startswith("00")}[key.lower()]
        if not ok:
            problems.append(f"{where}: {key.lower()} that is not the impossible form")
    for host in URL.findall(value):
        if not host_ok(host):
            problems.append(f"{where}: web address outside the reserved names ({host})")
    for host in DOMAIN.findall(value):
        if "@" not in value and not host_ok(host) and not value.startswith(("http://", "https://")):
            problems.append(f"{where}: domain outside the reserved names ({host})")
    if (TOKEN.match(value) and " " not in value and not re.fullmatch(r"[0-9a-f-]+", value)) or KEY_PREFIX.search(value):
        problems.append(f"{where}: token-like string")


def walk(node, key, where, problems, names):
    if isinstance(node, dict):
        for k, v in node.items():
            walk(v, k, f"{where}.{k}", problems, names)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk(v, key, f"{where}[{i}]", problems, names)
    elif isinstance(node, str):
        check_string(node, key, where, problems)
        if key == "narration" and node.count("/") >= 3:
            payer = node.rsplit("/", 1)[1].strip()
            if payer != "UNKNOWN PAYER" and payer not in {n.upper() for n in names if isinstance(n, str)}:
                problems.append(f"{where}: the name in the bank narration is not a person of this society's people.json")
        if key in NAME_KEYS and key != "full_name" and node not in SYSTEM_NAMES and node not in names:
            problems.append(f"{where}: name {node!r} is not a person of this society's people.json, a vendor, or the system")


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError) as exc:
        raise Unreadable(f"check_fixtures_fiction: cannot read {path} ({type(exc).__name__})")


def check_fixtures(root):
    if not os.path.isdir(root):
        print(f"check_fixtures_fiction: {root} is not a folder")
        return 2
    allow_path = os.path.join(root, "fiction-allowlist.json")
    if not os.path.isfile(allow_path):
        print(f"check_fixtures_fiction: the allowlist {allow_path} is missing")
        return 2
    try:
        allow = load(allow_path)
        given, family = set(allow["given_names"]), set(allow["family_names"])
        denied = set(allow.get("denied_names", []))
        groups = {}
        for folder, _, files in os.walk(root):
            for name in sorted(files):
                if name.endswith(".json") and name not in SKIP_FILES:
                    groups.setdefault(folder, {})[name] = load(os.path.join(folder, name))
    except Unreadable as exc:
        print(exc)
        return 2
    except (KeyError, TypeError):
        print("check_fixtures_fiction: the allowlist needs given_names and family_names lists")
        return 2
    problems = []
    for folder, files in sorted(groups.items()):
        people = files.get("people.json", {}).get("items", []) if isinstance(files.get("people.json"), dict) else []
        names = {p.get("full_name") for p in people if isinstance(p, dict)}
        names |= {s.get("name") for s in (files.get("society.json", {}).get("items", []) if isinstance(files.get("society.json"), dict) else []) if isinstance(s, dict)}
        names |= {v.get("name") for v in (files.get("vendors.json", {}).get("items", []) if isinstance(files.get("vendors.json"), dict) else []) if isinstance(v, dict)}
        for p in people:
            full = p.get("full_name", "") if isinstance(p, dict) else ""
            if full in denied:
                problems.append(f"{os.path.relpath(os.path.join(folder, 'people.json'), root)}: name {full!r} is on the denied list of well-known public figures")
            parts = full.split(" ", 1)
            if len(parts) != 2 or parts[0] not in given or parts[1] not in family:
                problems.append(f"{os.path.relpath(os.path.join(folder, 'people.json'), root)}: name {full!r} is not a given name plus a family name of the committed allowlist")
        for name, data in sorted(files.items()):
            rel = os.path.relpath(os.path.join(folder, name), root).replace(os.sep, "/")
            if not (isinstance(data, dict) and isinstance(data.get("society_id"), str) and isinstance(data.get("items"), list)):
                problems.append(f"{rel}: not a society envelope with society_id and items")
                continue
            walk(data["items"], "", rel, problems, names)
    for line in problems:
        print(line)
    if problems:
        print(f"{len(problems)} problem(s): the fixtures could hold real-looking data")
        return 1
    print("fixtures are fictitious: impossible phones, reserved emails, no long digit runs, impossible bank and tax ids")
    return 0


def strip_comments(text):
    """Remove // and /* */ comments but keep strings (and their line breaks), so a comment marker inside a string hides nothing."""
    out, i, n = [], 0, len(text)
    while i < n:
        ch = text[i]
        if ch in "\"'`":
            j = i + 1
            while j < n and text[j] != ch:
                j += 2 if text[j] == "\\" else 1
            out.append(text[i : j + 1])
            i = j + 1
        elif text.startswith("//", i):
            while i < n and text[i] != "\n":
                i += 1
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append("\n" * text.count("\n", i, j))
            i = j
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def check_source(root):
    if not os.path.isdir(root):
        print(f"check_fixtures_fiction: {root} is not a folder")
        return 2
    problems = []
    for folder, _, files in os.walk(root):
        for name in sorted(files):
            if not name.endswith(SCRIPT_SUFFIXES):
                continue
            path = os.path.join(folder, name)
            try:
                with open(path, encoding="utf-8") as fh:
                    text = fh.read()
            except (OSError, UnicodeDecodeError):
                print(f"check_fixtures_fiction: cannot read {path}")
                return 2
            code = strip_comments(text)
            patterns = [FORBIDDEN_CALLS] + ([] if name in CRYPTO_ALLOWED_IN else [CRYPTO_IMPORT])
            for pattern in patterns:
                for match in pattern.finditer(code):
                    number = code.count("\n", 0, match.start()) + 1
                    shown = " ".join(match.group(0).split())
                    problems.append(f"{os.path.relpath(path, root).replace(os.sep, '/')}:{number}: {shown} reads the clock or an unseeded random source")
    for line in problems:
        print(line)
    if problems:
        print(f"{len(problems)} forbidden call(s): the generator must be deterministic")
        return 1
    print("generator source is deterministic (no clock, no unseeded random)")
    return 0


def main(argv):
    args = argv[1:]
    if args[:1] == ["--source-dir"]:
        if len(args) != 2:
            print("check_fixtures_fiction: --source-dir needs a folder")
            return 2
        return check_source(args[1])
    default = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "packages", "api-mocks", "fixtures")
    return check_fixtures(args[0] if args else default)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
