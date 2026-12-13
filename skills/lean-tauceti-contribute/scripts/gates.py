#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check one committed Tau Ceti code change in the current checkout."""

import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import sys


def git(*args):
    return subprocess.check_output(["git", *args], text=True)


def revision(ref):
    return git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").strip()


def check_checkout(head, base):
    if revision("HEAD") != head or revision("origin/main") != base:
        raise ValueError("HEAD or origin/main moved. Recheck the new revision.")
    if git("status", "--porcelain", "--untracked-files=all"):
        raise ValueError("Tracked or untracked changes in the candidate checkout.")
    if git("ls-files", "--others", "--ignored", "--exclude-standard", "--", "TauCeti"):
        raise ValueError("Ignored files under TauCeti/ could affect the build.")


def check_scope(head, base):
    common = git("merge-base", head, base).strip()
    changes = git("diff", "--no-renames", "--name-only", "-z", common, head).split("\0")
    paths = [path for path in changes if path]
    if not paths or any(not p.startswith("TauCeti/") or not p.endswith(".lean") for p in paths):
        raise ValueError("This gate covers a nonempty diff of TauCeti/*.lean files only.")
    for pin in ("lean-toolchain", "lake-manifest.json"):
        if git("rev-parse", head + ":" + pin) != git("rev-parse", base + ":" + pin):
            raise ValueError(f"{pin} differs from origin/main. Check the upstream pins.")
    print("Merge base", common)
    for path in paths:
        print("Changed", repr(path))


def probe_hash(path):
    if path.is_relative_to(Path.cwd()) or path.suffix != ".lean" or not path.is_file():
        raise ValueError(f"Expected a Lean file outside the checkout: {path}")
    data = path.read_bytes()
    text = data.decode("utf-8")
    if not text.strip() or re.search(r"\b(sorry|sorryAx|admit|set_option)\b", text):
        raise ValueError(f"Empty probe, placeholder or option override in {path.name}")
    if path.name.startswith("consumer"):
        # A narrow, predictable probe format. The reviewer still checks that
        # the example exercises the advertised API and intended hypotheses.
        if not re.match(r"\s*module\s+import\s+TauCeti\.[\w.']+\s+(?:example|#check|#synth)\b", text):
            raise ValueError(f"Start {path.name} with module, one public TauCeti import and a use.")
        if len(re.findall(r"\bimport\b", text)) != 1:
            raise ValueError(f"Keep one public import in {path.name}.")
    return hashlib.sha256(data).hexdigest()


def gate(probes):
    if git("rev-parse", "--show-prefix").strip():
        raise ValueError("Run from the root of the Tau Ceti checkout.")
    head = revision("HEAD")
    base = revision("origin/main")
    print("Candidate", head)
    print("Upstream", base)
    check_checkout(head, base)
    check_scope(head, base)
    hashes = {}
    for probe in probes:
        path = probe.resolve(strict=True)
        hashes[path] = probe_hash(path)
        print("Probe", path.name, "SHA-256", hashes[path])

    if not any(path.name.startswith("consumer") for path in hashes):
        raise ValueError("Supply at least one consumer*.lean probe for the public API.")

    def step(*args):
        check_checkout(head, base)
        print("Running", *args, flush=True)
        subprocess.run(["lake", *args], check=True)

    step("build", "--iofail")
    step("test")
    step("lint")
    for path in hashes:
        if probe_hash(path) != hashes[path]:
            raise ValueError(f"Probe changed: {path.name}")
        step("env", "lean", "-DwarningAsError=true", str(path))
    check_checkout(head, base)
    for path, digest in hashes.items():
        if probe_hash(path) != digest:
            raise ValueError(f"Probe changed: {path.name}")
    print("PASS", head, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("probes", nargs="+", type=Path, help="external .lean probes, including a consumer*.lean public API check")
    args = parser.parse_args()
    try:
        gate(args.probes)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Gate failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
