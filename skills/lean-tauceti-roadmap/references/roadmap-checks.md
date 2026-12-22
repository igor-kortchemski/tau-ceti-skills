# Check a roadmap against its base

Follow the [contribution guide](https://github.com/TauCetiProject/TauCetiRoadmap/blob/main/CONTRIBUTING.md)
and [Goals workflow](https://github.com/TauCetiProject/TauCetiRoadmap/blob/main/.github/workflows/goals.yml)
at the upstream revision under review. Record the base and candidate commit
IDs. A successful Lean build leaves the dependency and classification checks
open.

## Check the proposed merge

Use CI results for this pair of commits or an isolated, clean test merge of
the candidate into the recorded upstream `main`. Keep the original checkout
untouched. In the example, `BASE` and `CANDIDATE` are the full commit IDs
recorded independently of the test merge. The example expects a fresh copy
with both parents available locally and the trusted base scripts intact.
For a third-party proposal, run all commands inside isolation with no network,
credentials, personal files or writable shared caches. If a script or one
of its dependencies changed, review it separately and use trusted tooling
to inspect the proposed content. Record any checks you cannot run.

This example uses Python 3.11+ for a change confined to `TauCetiRoadmap/`,
`Completed/` and `goals/fingerprint-changes/`. For a wider change, also
check the workflow's additional jobs on the PR head, including generator
tests, generated files and the dependency graph. From the root of the test
merge, run the six checks below and read each report. Keep logs outside
the checkout.

```sh
(
  set -u
  parents=$(git show -s --format=%P HEAD) || exit 1
  test "$parents" = "${BASE:?} ${CANDIDATE:?}" || exit 1
  changes=$(git status --porcelain --untracked-files=all) || exit 1
  test -z "$changes" || exit 1
  git diff --quiet "$BASE" HEAD -- .github/scripts || exit 1
  status=0
  python3 -B .github/scripts/check_roadmap_topics.py || status=1
  python3 -B .github/scripts/roadmap_ids.py || status=1
  python3 -B .github/scripts/gen_goals.py --validate "$BASE" || status=1
  python3 -B .github/scripts/gen_goals.py --changed "$BASE" || status=1
  python3 -B .github/scripts/check_sections.py --base "$BASE" || status=1
  python3 -B .github/scripts/check_fingerprint_changes.py --base "$BASE" || status=1
  exit "$status"
)
```

For a draft without a merge commit, run the applicable checks individually
on a scratch copy of the proposed tree against the recorded base. Label the
results provisional. Cover unchanged consumers of renamed or removed sections.

## Inspect the dependencies

For an edited section or a suspect edge, run
`python3 -B .github/scripts/gen_goals.py --material MyArea.2.3 --at HEAD`
with the actual key and revision. Use `--worktree` in place of `--at HEAD`
for uncommitted text. Compare the returned `needs` with each intended input,
including inherited dependencies. Read `held` and investigate missing or
unexpected edges. A missing separator can silently leave a reference attached
to the preceding supplier. Compare the prose and Lean imports as well.

For an open supplier, check the proposed merge on its own first. In a separate
isolated copy, include the supplier at its cited revision and repeat the
affected checks. Record the commit IDs, which failures disappear and which
remain. Keep the supplier listed as open until it lands.

## Classify existing sections

A change to the opening conventions or a cited signature can affect many
sections. Follow [Changing a section](https://github.com/TauCetiProject/TauCetiRoadmap#changing-a-section).
Check each changed fingerprint of an existing active section or item, including
both a numbered item and its parent when both change. The checker suggests
entries for a new `goals/fingerprint-changes/NAME.toml` in the same proposal.
Leave landed records untouched. New units need no entry.

- Choose `editorial` if the proof obligations stay identical, for example
  after correcting a page number. Check every item in a bulk entry.
- Choose `strengthened` if a new result is required, a hypothesis drops out
  or a prerequisite disappears. For example, extending a claim from positive
  indices to all natural indices adds the case zero.

Repeat the comparison after edits. In a review, flag missing or incorrect
classifications in the draft and leave corrections to the author.

## Trace axioms by module

After building the prototype, copy this probe to a scratch file outside the
submission. Replace both occurrences of the module name. Run
`lake env lean -DautoImplicit=false /path/to/axioms.lean` in the same isolated
environment. The probe is for inspection only. Test public uses
separately through ordinary imports.

```lean
import Lean
import TauCetiRoadmap.MyArea.Suggested

open Lean Elab Command in
run_cmd do
  let env ← getEnv
  let some idx := env.getModuleIdx? `TauCetiRoadmap.MyArea.Suggested
    | throwError "prototype module missing"
  for decl in env.header.moduleData[idx.toNat]!.constants do
    let axioms ← liftCoreM (collectAxioms decl.name)
    logInfo m!"{decl.name} {axioms}"
```

Check names across namespaces, including instances. Trace `sorryAx` and
unexpected axioms back to their sources. Distinguish an intended theorem
target from an admitted construction or an example that silently uses it.

An anonymous `example` may be absent from the compiled module. To check a
claim that its proof is independent, replay the exact statement and proof
body as a named theorem in a scratch copy at the same point in the source.
Run `#print axioms` on that theorem and trace any use of the target or its
helpers. A different proof establishes only that an independent proof exists.
