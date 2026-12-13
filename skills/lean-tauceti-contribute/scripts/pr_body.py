#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Render a local PR draft from the checkout's template and a completed note."""

import argparse
import json
from pathlib import Path
import re
import sys


def check_quality(template, notes):
    headings = re.findall(r"^(- Q[1-5] [^\n]+?:) *… *$", template, re.MULTILINE)
    if len(headings) != 5 or any(not h.startswith(f"- Q{i} ") for i, h in enumerate(headings, 1)):
        raise ValueError("Unrecognized upstream quality template. Read it before drafting.")
    lines = notes.splitlines()
    if lines.count("Quality pass:") != 1:
        raise ValueError("Include one Quality pass: block from the current template.")
    start = lines.index("Quality pass:") + 1
    if len(lines[start:]) != 5:
        raise ValueError("End the note with exactly five quality answers.")
    for heading, answer in zip(headings, lines[start:]):
        if not re.fullmatch(re.escape(heading) + r" (changed|checked|declined|n/a) [—–-] \S.*", answer):
            raise ValueError(f"Expected a status, dash and explanation after {heading}")


def render(args):
    notes = args.notes.read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", args.area):
        raise ValueError("Use the canonical roadmap directory name or none.")
    if not notes or notes.startswith("Quality pass:") or "…" in notes:
        raise ValueError("Supply the PR description and replace template ellipses.")
    if re.search(r"(?im)^\s*(Roadmap|Intention)\s*:|tauceti-target:", notes):
        raise ValueError("Remove existing attribution lines and target markers from the note.")
    template = Path(".github/pull_request_template.md").read_text(encoding="utf-8")
    check_quality(template, notes)
    parts = [notes, f"Roadmap: {args.area}"]
    if args.target_id is not None:
        if args.area == "none" or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.target_id):
            raise ValueError("A target needs a canonical area and a lowercase hyphenated ID.")
        if args.intention is not None:
            if args.intention <= 0:
                raise ValueError("The intention issue number must be positive.")
            parts.append(f"Intention: TauCetiProject/TauCetiRoadmap#{args.intention}")
        marker = json.dumps({"focus": args.area, "id": args.target_id}, separators=(",", ":"))
        parts.append(f"<!--tauceti-target:v1 {marker}-->")
    elif args.intention is not None:
        raise ValueError("Use an intention reference only for a roadmap target.")
    return "\n\n".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("area")
    parser.add_argument("notes", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--target-id", help="the ID agreed for this roadmap target")
    mode.add_argument("--non-target", action="store_true", help="improve already merged code")
    parser.add_argument("--intention", type=int, help="existing roadmap intention issue number")
    args = parser.parse_args()
    try:
        print(render(args))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
