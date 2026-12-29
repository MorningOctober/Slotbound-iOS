#!/usr/bin/env python3
"""Extract the notes for one version from CHANGELOG.md for use as release notes.

Usage:
    tools/changelog_notes.py <version> [changelog]
    tools/changelog_notes.py --fallback <version> [changelog]
    tools/changelog_notes.py --self-test

    <version>    number only, e.g. 1.3.1 (expanded to "## v1.3.1")
    [changelog]  defaults to CHANGELOG.md
    --fallback   print a default text and exit with 0 if the section is not found;
                 without it, exit with 1 so that the caller can handle it

Matching rules:
    - The heading starts with "## v<version>" and the next character is not a digit or a dot
      → "## v1.3.1 (2026-11-21) – based on PC v1.0.2" matches
      → "## v1.3.11" does not match (so v1.3.1 does not pick up v1.3.11)
    - The section ends at the next "## v<digit>" heading (### subheadings are kept)
    - Leading and trailing blank lines are removed

Why Python instead of awk:
    The macOS runner uses BSD awk (onetrue awk). In the C/POSIX locale, it fails
    on the Chinese text that CHANGELOG used to contain:
        awk: towc: multibyte conversion failure
    The extraction then failed and silently used the default text (this broke the v1.3.1 tag release).
    Python reads the file explicitly as UTF-8, regardless of the locale.
"""

from __future__ import annotations

import sys
from pathlib import Path

HEADING = "## v"


def extract(text: str, version: str) -> str:
    """Return the body of the version section, or an empty string if it is not found."""
    prefix = f"{HEADING}{version}"
    out: list[str] = []
    collecting = False

    for line in text.splitlines():
        if not collecting:
            if line.startswith(prefix):
                rest = line[len(prefix):]
                # A following digit or dot means a different version (v1.3.1 must not match v1.3.11)
                if rest == "" or not (rest[0].isdigit() or rest[0] == "."):
                    collecting = True
            continue

        # Next version heading -> stop
        if line.startswith(HEADING) and line[len(HEADING):len(HEADING) + 1].isdigit():
            break
        out.append(line)

    while out and not out[0].strip():
        out.pop(0)
    while out and not out[-1].strip():
        out.pop()

    return "\n".join(out)


def fallback_text(version: str) -> str:
    return (
        f"SlotBound iOS Port v{version}\n\n"
        "Install with LiveContainer to play. See CHANGELOG.md for details."
    )


def self_test() -> int:
    sample = """## v1.3.1 (2026-11-21) – based on PC v1.0.2

- First entry
- Second entry: LÖVE 11.5

## v1.3.0 (2026-11-21) – based on PC v1.0.2

- Old version entry

## v1.3.11 (future)

- Must not be picked up by 1.3.1
"""
    cases = [
        ("matches the current version", extract(sample, "1.3.1"), "- First entry\n- Second entry: LÖVE 11.5"),
        ("does not run into the next version", extract(sample, "1.3.1").count("Old version entry"), 0),
        ("does not match a longer version number", extract(sample, "1.3.1").count("Must not"), 0),
        ("extracts an older version", extract(sample, "1.3.0"), "- Old version entry"),
        ("extracts the longer version number", extract(sample, "1.3.11"), "- Must not be picked up by 1.3.1"),
        ("returns nothing for an unknown version", extract(sample, "9.9.9"), ""),
    ]
    failed = 0
    for name, got, want in cases:
        ok = got == want
        failed += 0 if ok else 1
        print(f"  {'PASS' if ok else 'FAIL'}  {name}")
        if not ok:
            print(f"        got={got!r}\n        want={want!r}")
    print(f"{'OK' if not failed else 'FAILED'}: {len(cases) - failed}/{len(cases)} self-test cases")
    return 0 if not failed else 1


def main(argv: list[str]) -> int:
    args = list(argv[1:])

    if args and args[0] == "--self-test":
        return self_test()

    fallback = False
    if args and args[0] == "--fallback":
        fallback = True
        args.pop(0)

    if not args or not args[0]:
        print("Usage: changelog_notes.py [--fallback] <version> [changelog] | --self-test", file=sys.stderr)
        return 2

    version = args[0]
    path = Path(args[1] if len(args) > 1 else "CHANGELOG.md")

    if not path.is_file():
        print(f"{path} not found", file=sys.stderr)
        if fallback:
            print(fallback_text(version))
            return 0
        return 1

    # Explicit UTF-8, independent of the runner's locale
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"Cannot read {path}: {exc}", file=sys.stderr)
        if fallback:
            print(fallback_text(version))
            return 0
        return 1

    notes = extract(text, version)
    if not notes.strip():
        print(f"{path} has no section for v{version}", file=sys.stderr)
        if fallback:
            print(fallback_text(version))
            return 0
        return 1

    print(notes)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
