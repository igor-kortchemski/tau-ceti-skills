# SPDX-License-Identifier: Apache-2.0
"""Replay the documented Goals checks on a synthetic merge with local stand-ins."""

import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / "skills"
REFERENCE = "references/roadmap-checks.md"


class RoadmapChecks(unittest.TestCase):
    def test_standalone_copies_agree(self):
        self.assertEqual((SKILLS / "lean-tauceti-roadmap" / REFERENCE).read_bytes(),
                         (SKILLS / "lean-tauceti-review" / REFERENCE).read_bytes())

    def test_goals_example(self):
        text = (SKILLS / "lean-tauceti-review" / REFERENCE).read_text()
        example, = re.findall(r"^```sh\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        repo = Path(tmp.name)
        env = dict(PATH=os.environ["PATH"], HOME=str(repo), GIT_CONFIG_NOSYSTEM="1",
                   GIT_AUTHOR_NAME="Fixture", GIT_COMMITTER_NAME="Fixture",
                   GIT_AUTHOR_EMAIL="fixture@example.invalid", GIT_COMMITTER_EMAIL="fixture@example.invalid")

        def git(*args):
            return subprocess.check_output(["git", *args], env=env, cwd=repo, text=True).strip()

        def check(command=example, **overrides):
            return subprocess.run(["sh", "-c", command], cwd=repo, env=env | overrides,
                                  text=True, capture_output=True, timeout=15)

        git("init", "-q", "-b", "main")
        scripts = repo / ".github/scripts"
        scripts.mkdir(parents=True)
        for name in ("check_roadmap_topics", "roadmap_ids", "gen_goals", "check_sections",
                     "check_fingerprint_changes"):
            (scripts / f"{name}.py").write_text("""import os, sys
from pathlib import Path
print(Path(__file__).stem, *sys.argv[1:])
sys.exit(int(os.environ.get("FAIL_AT") == Path(__file__).stem))
""")
        git("add", ".")
        git("commit", "-qm", "Initial scripts")
        stale = git("rev-parse", "HEAD")
        git("switch", "-qc", "candidate")
        (repo / "README.md").write_text("Example roadmap\n")
        git("add", "README.md")
        git("commit", "-qm", "Propose roadmap")
        env["CANDIDATE"] = git("rev-parse", "HEAD")
        git("switch", "-q", "main")
        git("commit", "--allow-empty", "-qm", "Advance main")
        base = env["BASE"] = git("rev-parse", "HEAD")
        git("merge", "-q", "--no-edit", "candidate")
        result = check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "check_roadmap_topics", "roadmap_ids", f"gen_goals --validate {base}",
            f"gen_goals --changed {base}", f"check_sections --base {base}",
            f"check_fingerprint_changes --base {base}",
        ])
        for wrong in ({"BASE": stale}, {"CANDIDATE": stale}):
            result = check(**wrong)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
        result = check(FAIL_AT="gen_goals")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("check_fingerprint_changes", result.stdout)
        git("switch", "-q", "candidate")
        (scripts / "gen_goals.py").write_text("print('Changed checker')\n")
        git("commit", "-qam", "Edit a checker")
        env["CANDIDATE"] = git("rev-parse", "HEAD")
        git("switch", "-qc", "second-merge", base)
        git("merge", "-q", "--no-edit", "candidate")
        # A shell can suppress errexit inside a condition. The guard must
        # still stop before executing any script from the changed checkout.
        for command in (example, f"if {example}then exit 0; else exit 1; fi"):
            result = check(command)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
        git("switch", "-q", "main")
        env["CANDIDATE"] = git("rev-parse", "HEAD^2")
        (repo / "README.md").write_text("Uncommitted edit\n")
        self.assertNotEqual(check().returncode, 0)
