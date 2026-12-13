# SPDX-License-Identifier: Apache-2.0
"""Check the installed skill layout using only the Python standard library."""

from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("lean-tauceti-contribute", "lean-tauceti-roadmap", "lean-tauceti-review")


class Package(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name) / "sample project"
        self.skills = self.project / ".claude/skills"
        for name in SKILLS:
            shutil.copytree(ROOT / "skills" / name, self.skills / name)

    def test_installed_layout(self):
        for name in SKILLS:
            skill = self.skills / name
            text = (skill / "SKILL.md").read_text()
            metadata = text.split("---\n", 2)[1]
            self.assertIn(f"name: {name}\n", metadata)
            self.assertIn("description:", metadata)
            self.assertTrue((skill / "agents/openai.yaml").is_file())
            for script in skill.glob("scripts/*.py"):
                result = subprocess.run(
                    [sys.executable, "-IB", str(script), "--help"], cwd=self.project,
                    capture_output=True, text=True, timeout=15,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("usage:", result.stdout.lower())

    def test_documentation_links(self):
        for page in [*ROOT.glob("*.md"), *self.skills.rglob("*.md")]:
            for target in re.findall(r"\]\(([^)]+)\)", page.read_text()):
                if target.startswith(("https://", "http://")):
                    continue
                path, _, fragment = target.partition("#")
                dest = (page.parent / path).resolve() if path else page.resolve()
                self.assertTrue(dest.exists(), (page.name, target))
                if fragment:
                    headings = re.findall(r"^#+ (.*)$", dest.read_text(), re.MULTILINE)
                    anchors = [re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings]
                    self.assertIn(fragment, anchors, (page.name, target))
