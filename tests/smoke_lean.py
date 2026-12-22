#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Exercise the contribution gate and roadmap probe with an installed Lean toolchain.

Run with a toolchain's actual bin directory, without a version manager shim.
The synthetic package has no external dependencies or Tau Ceti linters.
"""
from pathlib import Path
import argparse
import os
import re
import subprocess
import sys
import tempfile


def check_axioms(root, binaries):
    skill = Path(__file__).resolve().parents[1] / "skills/lean-tauceti-roadmap"
    text = (skill / "references/roadmap-checks.md").read_text()
    probe, = re.findall(r"^```lean\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)
    sample = """namespace Sample
def placeholder : Nat := by sorry
theorem claim : True := by sorry
example : True := claim
theorem replay : True := claim
theorem independent : True := trivial
class Witness : Prop where
  ok : True
instance viaClaim : Witness := ⟨claim⟩
def _root_.outside : Nat := by sorry
def computed : Nat := 7
end Sample
"""
    expected = {"Sample.placeholder [sorryAx]", "Sample.claim [sorryAx]",
                "Sample.replay [sorryAx]", "Sample.independent []",
                "Sample.viaClaim [sorryAx]", "outside [sorryAx]", "Sample.computed []"}
    for label, header in (("legacy", ""), ("module", "module\npublic section\n")):
        project = root / label
        src = Path("TauCetiRoadmap/MyArea/Suggested.lean")
        (project / src.parent).mkdir(parents=True)
        (project / src).write_text(header + sample)
        (project / "axioms.lean").write_text(probe)
        for args in (["-o", src.with_suffix(".olean"), src], ["axioms.lean"]):
            result = subprocess.run(
                [binaries / "lean", "-DautoImplicit=false", *args], cwd=project, text=True,
                env=dict(HOME=str(root), LEAN_PATH=str(project), LEAN_NUM_THREADS="2"),
                capture_output=True, timeout=60,
            )
            assert result.returncode == 0, result.stdout + result.stderr
        missing = expected.difference(result.stdout.splitlines())
        assert not missing, (missing, result.stdout)
        print(f"Roadmap axiom probe ({label}) passed")


def smoke(root, binaries):
    gate = Path(__file__).resolve().parents[1] / "skills/lean-tauceti-contribute/scripts/gates.py"
    project = root / "fixture"
    (project / "TauCeti").mkdir(parents=True)
    env = dict(PATH=str(binaries) + os.pathsep + os.environ["PATH"], HOME=str(root),
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
               GIT_AUTHOR_NAME="Fixture", GIT_COMMITTER_NAME="Fixture",
               GIT_AUTHOR_EMAIL="fixture@example.invalid", GIT_COMMITTER_EMAIL="fixture@example.invalid",
               LEAN_NUM_THREADS="2")

    def run(*command):
        return subprocess.run(command, cwd=project, env=env, text=True, capture_output=True, timeout=60)

    def checked(*command):
        result = run(*command)
        if result.returncode:
            print(result.stdout, result.stderr)
            result.check_returncode()
        return result.stdout.strip()

    def commit(message):
        checked("git", "add", ".")
        checked("git", "commit", "-qm", message)
        return checked("git", "rev-parse", "HEAD")

    print(checked("lean", "--version"))
    print(checked("lake", "--version"))
    checked("git", "init", "-q", "-b", "main")
    (project / ".gitignore").write_text(".lake/\n")
    (project / "lean-toolchain").write_text("leanprover/lean4:v4.37.0-rc2\n")
    (project / "lakefile.toml").write_text("""name = "fixture"
defaultTargets = ["TauCeti"]
testDriver = "TauCetiTests"
builtinLint = true

[[lean_lib]]
name = "TauCeti"
roots = ["TauCeti", "TauCeti.Addition"]

[[lean_lib]]
name = "TauCetiTests"
""")
    (project / "TauCeti.lean").write_text("module\npublic import TauCeti.Addition\n")
    addition = project / "TauCeti/Addition.lean"
    base_text = """module

namespace TauCeti

public theorem addZero (n : Nat) : n + 0 = n := Nat.add_zero n

end TauCeti
"""
    addition.write_text(base_text)
    (project / "TauCetiTests.lean").write_text("""module
import TauCeti

example (n : Nat) : n + 0 = n := TauCeti.addZero n
""")
    checked("lake", "build")
    base = commit("Base")
    checked("git", "update-ref", "refs/remotes/origin/main", base)
    addition.write_text(base_text.replace("end TauCeti", """private theorem internalZeroAdd (n : Nat) : 0 + n = n := Nat.zero_add n

public theorem zeroAdd (n : Nat) : 0 + n = n := internalZeroAdd n

end TauCeti"""))
    candidate = commit("Add public theorem")
    cases = {
        "consumer pass": "module\nimport TauCeti.Addition\nexample (n : Nat) : 0 + n = n := TauCeti.zeroAdd n\n",
        "consumer private": "module\nimport TauCeti.Addition\nexample (n : Nat) : 0 + n = n := TauCeti.internalZeroAdd n\n",
        "consumer wide": "module\nimport all TauCeti.Addition\nexample (n : Nat) : 0 + n = n := TauCeti.zeroAdd n\n",
        "basic": "module\nimport all TauCeti.Addition\n#check TauCeti.internalZeroAdd\n",
        "consumer empty": "module\nimport TauCeti.Addition\n",
        "consumer hole": "module\nimport TauCeti.Addition\nexample (n : Nat) : 0 + n = n := by sorry\n",
    }
    for case, body in cases.items():
        probe = root / f"{case}.lean"
        probe.write_text(body)
        result = run(sys.executable, "-B", str(gate), str(probe))
        print(case, "returned", result.returncode)
        if case == "consumer pass":
            assert result.returncode == 0 and result.stdout.splitlines()[-1] == "PASS " + candidate, result.stdout + result.stderr
        else:
            assert result.returncode == 1 and "PASS " not in result.stdout
            if case == "consumer private":
                assert "internalZeroAdd" in result.stdout + result.stderr and "Running env lean" in result.stdout
            else:
                assert "Running build" not in result.stdout
    assert checked("git", "status", "--porcelain") == ""
    print("Lean smoke test passed")



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bin", type=Path, help="directory containing the Lean and Lake executables")
    args = parser.parse_args()
    binaries = args.bin.resolve(strict=True)
    if not all((binaries / name).is_file() for name in ("lean", "lake")):
        parser.error("Expected both lean and lake in the provided bin directory.")
    if not __debug__:
        parser.error("Run with assertions enabled.")
    with tempfile.TemporaryDirectory() as temporary:
        check_axioms(Path(temporary), binaries)
        smoke(Path(temporary), binaries)
