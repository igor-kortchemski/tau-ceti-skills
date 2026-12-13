#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Find duplicate leads in local Git revisions and, on request, public indexes."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def grep(repo, tree, revision, terms):
    print(f"\n{tree} at {revision}", flush=True)
    expressions = [arg for term in terms for arg in ("-e", term)]
    args = ["git", "-C", str(repo), "grep", "-niF", *expressions, revision, "--", f"{tree}/*.lean"]
    result = subprocess.run(args)
    if result.returncode == 1:
        print("No literal matches.")
    elif result.returncode:
        result.check_returncode()


def local_search(terms):
    base = git("rev-parse", "--verify", "origin/main^{commit}")
    grep(".", "TauCeti", base, terms)
    manifest = json.loads(git("show", base + ":lake-manifest.json"))
    mathlib = next((p for p in manifest["packages"] if p["name"] == "mathlib"), None)
    if not mathlib or not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", mathlib.get("rev", "")):
        raise ValueError("Cannot identify the pinned Mathlib commit.")
    grep(Path(".lake/packages/mathlib"), "Mathlib", mathlib["rev"], terms)


def get_json(url, params):
    request = Request(url + "?" + urlencode(params), headers={"User-Agent": "tau-ceti-duplicate-search"})
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def show_hits(rows):
    if not isinstance(rows, list):
        raise ValueError("Expected a list of search results.")
    for row in rows:
        print(f"  #{int(row['number'])}", json.dumps(row["title"]))


def github(repo, query):
    print(f"\nGitHub {repo} {query}")
    data = get_json("https://api.github.com/search/issues", {
        "q": f"repo:TauCetiProject/{repo} is:open {query}", "per_page": 100,
    })
    show_hits(data["items"])
    if data["incomplete_results"] or data["total_count"] > len(data["items"]):
        raise ValueError("Partial GitHub results. Inspect remaining pages or narrow the search.")


def forgejo(query):
    print(f"\nForgejo {query}")
    data = get_json("https://git.taucetiproject.org/api/v1/repos/issues/search", {
        "owner": "TauCetiProject", "type": "pulls", "state": "open", "q": query, "limit": 50,
    })
    show_hits(data)
    if len(data) >= 50:
        raise ValueError("Possibly truncated Forgejo results. Inspect remaining pages.")


def claims(area):
    prefix = f"refs/tauceti-claims/author/{area}/"
    for repo in ["tauceti-claims", "TauCeti"]:
        print(f"\nGitHub {repo} author refs (check expiry separately)")
        refs = git("ls-remote", "--refs", f"https://github.com/TauCetiProject/{repo}.git", prefix + "*")
        for line in refs.splitlines():
            _, ref = line.split("\t")
            print(" ", json.dumps(ref.removeprefix(prefix)))


def online_search(area, terms):
    claims(area)
    github("TauCetiRoadmap", f'is:issue label:intention "{area}" in:title,body')
    github("TauCeti", f'is:pr label:"roadmap/{area}"')
    forgejo(f"Roadmap: {area}")
    for term in terms:
        github("TauCeti", f'is:pr "{term}" in:title,body')
        forgejo(term)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("area", help="canonical roadmap directory name")
    parser.add_argument("terms", nargs="+", help="target ID, declaration names or short phrases")
    parser.add_argument("--online", action="store_true", help="send the area and terms to public indexes")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", args.area):
        parser.error("Expected a canonical roadmap directory name.")
    if any(not t.strip() or not t.isprintable() or '"' in t for t in args.terms):
        parser.error("Use nonempty terms without double quotes or control characters.")
    try:
        local_search(args.terms)
        if args.online:
            online_search(args.area, args.terms)
        else:
            print("Local search only. Claims, intentions and open pull requests remain unchecked.")
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        print(f"Incomplete search: {error}", file=sys.stderr)
        return 2
    print("Inspect results and compare statements and definitions before drawing conclusions.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
