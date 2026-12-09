#!/usr/bin/env python3
"""Wrap prose lines of a markdown file at 80 chars, in place.

Protected (never wrapped):
  - fenced code blocks (``` ... ```)
  - markdown table rows (lines starting with '|')
  - headings (lines starting with '#')
  - citation entries: a line starting with '(N)' plus its continuation
    lines up to the next blank line

Usage:  python scripts/wrap_markdown.py README.md [--width 80] [--dry-run]
"""

import argparse
import re
import textwrap

CITATION_START = re.compile(r"^\(\d+\)")


def wrap_file(path, width=80, dry_run=False):
    lines = open(path).read().splitlines()
    out = []
    in_code = False
    in_citation = False

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            in_citation = False
            out.append(line)
            continue
        if in_code or stripped == "":
            if stripped == "":
                in_citation = False
            out.append(line)
            continue
        # protected line types
        if (
            stripped.startswith("|")
            or stripped.startswith("#")
            or stripped.startswith("[*]")
        ):
            out.append(line)
            continue
        if CITATION_START.match(stripped):
            in_citation = True
            out.append(line)
            continue
        if in_citation:
            out.append(line)
            continue
        # prose: wrap with hanging indent for list items
        indent = line[: len(line) - len(line.lstrip())]
        sub = indent + ("  " if stripped.startswith("- ") else "")
        out.extend(
            textwrap.wrap(
                line, width=width, initial_indent=indent, subsequent_indent=sub
            )
        )

    text = "\n".join(out) + "\n"
    if dry_run:
        print(text, end="")
    else:
        open(path, "w").write(text)
        print(f"wrapped {path} at {width} chars")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    ap.add_argument("--width", type=int, default=80)
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="print result instead of modifying the file",
    )
    args = ap.parse_args()
    wrap_file(args.file, args.width, args.dry_run)


if __name__ == "__main__":
    main()
