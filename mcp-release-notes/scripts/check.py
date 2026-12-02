"""Validate the editorial sections of an MCP server's CHANGELOG.md."""

import argparse
from pathlib import Path
import re
import subprocess
import sys


NUMBER = r"(?:0|[1-9][0-9]*)"
PRERELEASE_ID = rf"(?:{NUMBER}|[0-9A-Za-z-]*[A-Za-z-][0-9A-Za-z-]*)"
VERSION = re.compile(
    rf"v{NUMBER}\.{NUMBER}\.{NUMBER}"
    rf"(?:-{PRERELEASE_ID}(?:\.{PRERELEASE_ID})*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
)
CATEGORIES = {"Added", "Changed", "Fixed", "Removed", "Deprecated", "Security"}
PR_LINK = re.compile(
    r"\[([^\[\]\n]+)\]\(https://github\.com/"
    r"([A-Za-z0-9-]+/[A-Za-z0-9_.-]+)/pull/([1-9][0-9]*)/?\)"
)
CHANGELOG = "CHANGELOG.md"


class NotesError(ValueError):
    pass


def sections(document):
    """Index level-two headings, ignoring lookalike headings inside fenced examples."""
    result = {}
    body = None
    fence = None
    for number, line in enumerate(document.splitlines(), 1):
        marker = re.match(r"^ {0,3}(\x60{3,}|~{3,})(.*)$", line)
        if marker:
            run, rest = marker.groups()
            if fence is None:
                fence = run
            elif run.startswith(fence) and not rest.strip():
                fence = None
        elif fence is None and (heading := re.fullmatch(r"##[ \t]+(.+?)\s*", line)):
            name = heading[1]
            if name in result:
                raise NotesError(f"{CHANGELOG}:{number}: duplicate heading {name!r}")
            body = []
            result[name] = (number, line, body)
            continue
        if body is not None:
            body.append((number, line))
    return result


def pull_requests(entry, number):
    matches = list(PR_LINK.finditer(entry))
    if not matches or entry[matches[-1].end():] not in ("", ")"):
        raise NotesError(f"{CHANGELOG}:{number}: end this bullet with a GitHub pull request link")
    if not entry[:matches[0].start()].strip(" ("):
        raise NotesError(f"{CHANGELOG}:{number}: describe the change before linking its PR")
    result = []
    for link in matches:
        label, repo, pr = link.groups()
        if re.fullmatch(r"#\d+", label) and label != f"#{pr}":
            raise NotesError(f"{CHANGELOG}:{number}: {label} links to PR #{pr}")
        result.append((repo, pr))
    return result


def entries(name, section):
    position, header, lines = section
    if header != f"## {name}":
        raise NotesError(f"{CHANGELOG}:{position}: write the heading exactly as ## {name}")
    category = None
    seen = set()
    count = 0
    bullet = []
    start = 0
    refs = {}
    for number, line in [*lines, (0, "")]:
        marker = re.match(r"^[-*+] +(.*)$", line)
        heading = re.fullmatch(r"### +(.+?)\s*", line)
        if bullet and line.strip() and line.startswith((" ", "\t")):
            if re.match(r"^\s+(?:[-*+]|\d+[.)])\s", line):
                raise NotesError(f"{CHANGELOG}:{number}: use a separate change bullet")
            bullet.append(line.strip())
            continue
        if bullet:
            for ref in pull_requests(" ".join(bullet).rstrip(), start):
                refs.setdefault(ref, start)
            bullet = []
        if not line.strip():
            continue
        if heading:
            if category and not count:
                raise NotesError(f"{CHANGELOG}:{number}: omit empty category {category!r}")
            category = heading[1]
            if category not in CATEGORIES or category in seen:
                raise NotesError(f"{CHANGELOG}:{number}: unexpected or repeated category {category!r}")
            seen.add(category)
            count = 0
        elif marker and category:
            bullet = [marker[1]]
            start = number
            count += 1
        elif category or marker or re.match(r"^\s*(?:#|\d+[.)]\s|[-*+]\s|\x60{3,}|~{3,})", line):
            raise NotesError(f"{CHANGELOG}:{number}: use a change bullet under a supported category")
        # Prose before the first category is an optional summary or upgrade note.
    if category and not count:
        raise NotesError(f"{CHANGELOG}: omit empty category {category!r} in {name}")
    if name != "Unreleased" and not refs:
        raise NotesError(f"{CHANGELOG}: {name} needs at least one linked change bullet")
    return refs


def run(*args):
    process = subprocess.run(args, capture_output=True, text=True)
    if process.returncode:
        raise NotesError(process.stderr.strip() or f"{args[0]} exited {process.returncode}")
    return process.stdout.strip()


def prior_sections(base):
    if base == "0" * 40:
        return {}
    commit = run("git", "rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}")
    if not run("git", "ls-tree", "--name-only", commit, "--", CHANGELOG):
        return {}
    return sections(run("git", "show", f"{commit}:{CHANGELOG}"))


def verify_merged(repo, pr):
    return run("gh", "api", "--hostname", "github.com", f"repos/{repo}/pulls/{pr}", "--jq", ".merged") == "true"


def check(document, prior=None, release=None, merged=verify_merged):
    current = sections(document)
    if next(iter(current), None) != "Unreleased":
        raise NotesError(f"{CHANGELOG}: the first level-two heading must be ## Unreleased")
    entries("Unreleased", current["Unreleased"])
    versions = []
    if prior is not None:
        versions = [name for name in current if name != "Unreleased" and name not in prior]
    if release is not None and release not in versions:
        versions.append(release)
    checked = set()
    for version in versions:
        if not VERSION.fullmatch(version) or version not in current:
            raise NotesError(f"{CHANGELOG}: expected an exact ## vX.Y.Z heading for {version!r}")
        for ref, line in entries(version, current[version]).items():
            if ref in checked:
                continue
            repo, pr = ref
            try:
                is_merged = merged(repo, pr)
            except (NotesError, OSError) as exc:
                raise NotesError(f"{CHANGELOG}:{line}: could not verify {repo}#{pr}: {exc}") from exc
            if not is_merged:
                raise NotesError(f"{CHANGELOG}:{line}: {repo}#{pr} must be merged for {version}")
            checked.add(ref)
    return ["Unreleased", *versions]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="git revision before the change")
    parser.add_argument("--release", help="exact release to validate, including its merged PRs")
    args = parser.parse_args()
    try:
        prior = prior_sections(args.base) if args.base else None
        checked = check(Path(CHANGELOG).read_text(encoding="utf-8"), prior, args.release)
    except (NotesError, OSError, UnicodeError) as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"{CHANGELOG}: checked {', '.join(checked)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
