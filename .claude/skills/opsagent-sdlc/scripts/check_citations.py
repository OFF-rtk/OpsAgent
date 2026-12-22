"""Citation check for a trace brief (core/constitution.md, Article III). Adapted from the developer's sdlc-core kit.

Checks one research.md against the repository it describes:
  1. The required sections exist: Scope traced, Entry points, Behaviour today,
     Completeness claims, Not verifiable locally, Open questions.
  2. Every `path:LINE` or `path:START-END` citation names a file tracked in the repository,
     and the cited lines exist. A bare file name that matches several files is ambiguous.
  3. Every bullet under "Behaviour today" carries at least one citation.
  4. Every bullet under "Completeness claims" states the search that backs it, in backticks.

Usage: python -I check_citations.py <research.md> --repo <worktree>
Prints a markdown list of problems. Exit code 0 when clean, 1 when there are problems,
2 when the input cannot be read.
"""
import os
import re
import subprocess
import sys

REQUIRED = [
    "scope traced",
    "entry points",
    "behaviour today",
    "completeness claims",
    "not verifiable locally",
    "open questions",
]
EXT = r"php|js|jsx|ts|tsx|mjs|cjs|sql|py|md|json|ya?ml|sh|ps1|css|scss|html|vue|twig|txt|toml|ini|env"
NOEXT = r"Dockerfile|Makefile|Procfile|Gemfile|LICENSE|CODEOWNERS"
CITE = re.compile(r"((?:[\w.\-@]+/)*(?:[\w.\-@]+\.(?:" + EXT + r")|(?:" + NOEXT + r"))):(\d+)(?:-(\d+))?")
HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
BULLET = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+\S")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def sections(text):
    """Map lower-cased heading text -> list of lines under it (until the next heading of any level)."""
    out, current = {}, None
    for line in text.splitlines():
        m = HEADING.match(line)
        if m:
            current = m.group(2).strip().lower()
            out.setdefault(current, [])
        elif current is not None:
            out[current].append(line)
    return out


def find_section(secs, name):
    for heading, lines in secs.items():
        if name in heading:
            return lines
    return None


def bullets(lines):
    """Group a section's lines into bullets (a bullet plus its indented continuation lines)."""
    items, cur = [], None
    for line in lines:
        if BULLET.match(line):
            if cur is not None:
                items.append(cur)
            cur = line.strip()
        elif cur is not None and line.strip() and line.startswith((" ", "\t")):
            cur += " " + line.strip()
        elif not line.strip() and cur is not None:
            items.append(cur)
            cur = None
    if cur is not None:
        items.append(cur)
    return items


def is_none(items, lines):
    text = " ".join(l.strip() for l in lines).strip().lower().strip("-*. ")
    return text in ("none", "none.", "n/a") or (len(items) == 1 and items[0].lower().strip("-*. ") in ("none", "none."))


def main(args):
    if len(args) != 3 or args[1] != "--repo":
        print("usage: python -I check_citations.py <research.md> --repo <worktree>")
        return 2
    path, repo = args[0], args[2]
    try:
        text = read(path)
    except OSError as e:
        print(f"- Cannot read {path}: {e}")
        return 2

    problems = []
    secs = sections(text)

    for name in REQUIRED:
        if find_section(secs, name) is None:
            problems.append(f"Missing required section: **{name.capitalize()}** (write \"none\" if empty)")

    tracked = subprocess.run(["git", "-C", repo, "ls-files"], capture_output=True, text=True)
    if tracked.returncode != 0:
        print(f"- Cannot list files in {repo}: {tracked.stderr.strip()}")
        return 2
    files = tracked.stdout.splitlines()
    by_base = {}
    for f in files:
        by_base.setdefault(os.path.basename(f), []).append(f)
    line_counts = {}

    def count_lines(rel):
        if rel not in line_counts:
            try:
                with open(os.path.join(repo, rel), encoding="utf-8", errors="replace") as fh:
                    line_counts[rel] = sum(1 for _ in fh)
            except OSError:
                line_counts[rel] = -1
        return line_counts[rel]

    seen = set()
    for ref, start, end in CITE.findall(text):
        key = (ref, start, end)
        if key in seen:
            continue
        seen.add(key)
        ref_clean = ref[2:] if ref.startswith("./") else ref
        if ref_clean in files:
            # An exact path from the repository root always wins, including root-level files.
            matches = [ref_clean]
        elif "/" in ref_clean:
            matches = [f for f in files if f.endswith("/" + ref_clean)]
        else:
            matches = by_base.get(ref_clean, [])
        label = f"`{ref}:{start}{'-' + end if end else ''}`"
        if not matches:
            problems.append(f"{label}: no tracked file matches `{ref}`")
            continue
        if len(matches) > 1:
            problems.append(f"{label}: ambiguous, matches {len(matches)} files (give a longer path): " + ", ".join(matches[:4]))
            continue
        n = count_lines(matches[0])
        last = int(end or start)
        if n < 0:
            problems.append(f"{label}: `{matches[0]}` is tracked but cannot be read in the worktree")
        elif int(start) < 1 or last > n or (end and int(end) < int(start)):
            problems.append(f"{label}: line out of range (`{matches[0]}` has {n} lines)")

    behaviour = find_section(secs, "behaviour today")
    if behaviour is not None:
        items = bullets(behaviour)
        if not is_none(items, behaviour):
            for b in items:
                if not CITE.search(b):
                    problems.append(f"Behaviour today: claim without a `path:line` citation: \"{b[:120]}\"")

    complete = find_section(secs, "completeness claims")
    if complete is not None:
        items = bullets(complete)
        if not is_none(items, complete):
            for b in items:
                if "`" not in b:
                    problems.append(f"Completeness claims: no search stated (put the exact search in backticks): \"{b[:120]}\"")

    if problems:
        print(f"Citation check FAILED for {path}: {len(problems)} problem(s)")
        for p in problems:
            print(f"- {p}")
        return 1
    print(f"Citation check passed for {path} ({len(seen)} citation(s) verified)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
