# SPDX-License-Identifier: Apache-2.0
"""Offline contribution checks on synthetic commits, a fake Lake and local API responses."""

from contextlib import redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPTS = Path(__file__).resolve().parents[1] / "skills/lean-tauceti-contribute/scripts"
QUESTIONS = [f"- Q{i} Example check {i}:" for i in range(1, 6)]
TEMPLATE = "\n".join(f"{line} …" for line in QUESTIONS)
NOTE = "This change supplies the sample lemma.\n\nQuality pass:\n" + "\n".join(
    f"{line} checked — Compared the relevant example." for line in QUESTIONS
)


def run_script(name, *args, cwd, env=None):
    return subprocess.run(
        [sys.executable, "-I", "-B", str(SCRIPTS / name), *args],
        cwd=cwd, env=env, capture_output=True, text=True, timeout=30,
    )


class ContributionCheckout(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.repo = self.root / "sample"
        self.repo.mkdir()
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                        GIT_AUTHOR_NAME="Fixture", GIT_COMMITTER_NAME="Fixture",
                        GIT_AUTHOR_EMAIL="fixture@example.invalid", GIT_COMMITTER_EMAIL="fixture@example.invalid")
        self.git("init", "-q")
        (self.repo / ".gitignore").write_text(".lake/\n*.scratch\n")
        (self.repo / "lean-toolchain").write_text("sample")
        self.mathlib = self.repo / ".lake/packages/mathlib"
        (self.mathlib / "Mathlib").mkdir(parents=True)
        self.git("init", "-q", cwd=self.mathlib)
        (self.mathlib / "Mathlib/Sample.lean").write_text("def fromDependency := 1\n")
        self.git("add", ".", cwd=self.mathlib)
        self.git("commit", "-qm", "Dependency", cwd=self.mathlib)
        dependency = self.git("rev-parse", "HEAD", cwd=self.mathlib)
        (self.repo / "lake-manifest.json").write_text(json.dumps({
            "packages": [{"name": "mathlib", "rev": dependency}],
        }))
        self.library = self.repo / "TauCeti"
        self.library.mkdir()
        (self.library / "Sample.lean").write_text("def fromMain := 1\n")
        self.commit("Base")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        (self.library / "Addition.lean").write_text("def addedHere := 1\n")
        self.commit("Candidate")
        self.head = self.git("rev-parse", "HEAD")
        self.probe = self.root / "consumer sample.lean"
        self.probe.write_text("module\nimport TauCeti.Addition\nexample : Nat := addedHere\n")
        lake = self.root / "lake"
        lake.write_text("""#!/usr/bin/env python3
from pathlib import Path
import json, os, subprocess, sys
with Path(os.environ["CALLS"]).open("a") as out:
    print(json.dumps(sys.argv[1:]), file=out)
if os.environ.get("DIRTY") == sys.argv[1]:
    Path("changes").write_text("new file")
if os.environ.get("MOVE_REF") == sys.argv[1]:
    subprocess.run(["git", "update-ref", "refs/remotes/origin/main", "HEAD"], check=True)
if os.environ.get("EDIT_PROBE") and sys.argv[1] == "env":
    Path(sys.argv[-1]).write_text("module\\nimport TauCeti.Sample\\n")
if os.environ.get("FAIL_AT") == sys.argv[1]:
    sys.exit(1)
""")
        lake.chmod(0o755)
        self.calls = self.root / "calls"
        self.env.update(PATH=str(self.root) + os.pathsep + os.environ["PATH"], CALLS=str(self.calls))

    def git(self, *args, cwd=None):
        return subprocess.check_output(["git", *args], cwd=cwd or self.repo, env=self.env, text=True).strip()

    def commit(self, message):
        self.git("add", ".")
        self.git("commit", "-qm", message)

    def gate(self, **overrides):
        return run_script("gates.py", self.probe, cwd=self.repo, env=self.env | overrides)

    def test_committed_candidate_and_probes(self):
        result = self.gate()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[-1], "PASS " + self.head)
        self.assertEqual([json.loads(line) for line in self.calls.read_text().splitlines()], [
            ["build", "--iofail"], ["test"], ["lint"],
            ["env", "lean", "-DwarningAsError=true", str(self.probe.resolve())],
        ])

    def test_gate_stops_at_failed_check(self):
        result = self.gate(FAIL_AT="test")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("PASS", result.stdout)
        self.assertNotIn("lint", self.calls.read_text())

    def test_gate_rejects_changes_during_run(self):
        original = self.probe.read_text()
        self.assertNotEqual(self.gate(EDIT_PROBE="1").returncode, 0)
        self.probe.write_text(original)
        self.assertIn("untracked changes", self.gate(DIRTY="env").stderr)

    def test_gate_invalidates_a_moved_base(self):
        result = self.gate(MOVE_REF="lint")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("origin/main moved", result.stderr)
        self.assertNotIn("PASS", result.stdout)

    def test_gate_rejects_untracked_ignored_and_out_of_scope_content(self):
        extra = self.repo / "extra"
        extra.write_text("untracked")
        self.assertNotEqual(self.gate().returncode, 0)
        ignored = self.library / "file.scratch"
        extra.rename(ignored)
        self.assertNotEqual(self.gate().returncode, 0)
        ignored.rename(extra)
        self.commit("Other content")
        self.assertNotEqual(self.gate().returncode, 0)
        self.assertFalse(self.calls.exists())

    def test_gate_rejects_wide_import_and_hole(self):
        for text in ["import all TauCeti.Sample", "import TauCeti.Sample\nexample : True := by sorry"]:
            self.probe.write_text("module\n" + text)
            self.assertNotEqual(self.gate().returncode, 0)
        self.assertFalse(self.calls.exists())

    def test_gate_requires_a_public_consumer(self):
        for body in ["", "-- example : True := trivial", "import TauCeti.Sample\n#check addedHere"]:
            self.probe.write_text("module\nimport TauCeti.Addition\n" + body)
            self.assertNotEqual(self.gate().returncode, 0)
        self.probe = self.root / "diagnostic.lean"
        self.probe.write_text("module\nimport all TauCeti.Addition\n#check addedHere\n")
        self.assertIn("consumer*.lean", self.gate().stderr)
        self.assertFalse(self.calls.exists())

    def test_local_search_uses_base_and_pin(self):
        result = run_script("dup_search.py", "Sample", "fromMain", "fromDependency", "addedHere",
                            cwd=self.repo, env=self.env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("fromMain", result.stdout)
        self.assertIn("fromDependency", result.stdout)
        self.assertNotIn("addedHere", result.stdout)
        self.assertIn("Local search only", result.stdout)
        self.mathlib.rename(self.root / "library")
        missing = run_script("dup_search.py", "Sample", "noMatch", cwd=self.repo, env=self.env)
        self.assertEqual(missing.returncode, 2)
        self.assertIn("Incomplete", missing.stderr)


class DraftAndSearch(unittest.TestCase):
    def draft(self, *args, notes=NOTE, template=TEMPLATE):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".github").mkdir()
            (root / ".github/pull_request_template.md").write_text(template, encoding="utf-8")
            (root / "note.md").write_text(notes, encoding="utf-8")
            return run_script("pr_body.py", "SampleArea", "note.md", *args, cwd=root)

    def test_target_and_followup(self):
        result = self.draft("--target-id", "sample-target", "--intention", "1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Roadmap: SampleArea", result.stdout)
        self.assertIn("Intention: TauCetiProject/TauCetiRoadmap#1", result.stdout)
        self.assertIn('<!--tauceti-target:v1 {"focus":"SampleArea","id":"sample-target"}-->', result.stdout)
        followup = self.draft("--non-target")
        self.assertEqual(followup.returncode, 0, followup.stderr)
        self.assertNotIn("tauceti-target", followup.stdout)
        self.assertNotIn("Intention:", followup.stdout)

    def test_draft_rejects_stale_or_incomplete_notes(self):
        for notes in [NOTE.replace("Q1", "Q6"), NOTE.replace("checked", "…"), "Roadmap: other\n" + NOTE,
                      "<!--tauceti-target:v1 {}-->\n" + NOTE]:
            self.assertNotEqual(self.draft("--target-id", "sample", notes=notes).returncode, 0)
        self.assertNotEqual(self.draft("--non-target", template="different template").returncode, 0)

    def test_partial_indexes_never_report_success(self):
        spec = importlib.util.spec_from_file_location("dup_search", SCRIPTS / "dup_search.py")
        search = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(search)
        row = {"number": 1, "title": "Synthetic"}
        response = {"total_count": 2, "items": [row], "incomplete_results": False}
        with redirect_stdout(io.StringIO()), patch.object(search, "get_json", side_effect=[response, [row] * 50]):
            with self.assertRaises(ValueError):
                search.github("TauCeti", "sample")
            with self.assertRaises(ValueError):
                search.forgejo("sample")
