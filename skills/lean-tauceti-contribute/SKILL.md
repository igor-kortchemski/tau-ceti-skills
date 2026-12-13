---
name: lean-tauceti-contribute
description: Prepare a local Lean code contribution to TauCetiProject/TauCeti. Use for merged roadmap targets and improvements to existing code, duplicate searches, consumer probes, exact-commit build checks, a draft PR description or a response to code review.
license: CC-BY-4.0
---

# Prepare a Tau Ceti code contribution

Work in an existing Tau Ceti checkout. Return the patch, evidence and draft
text to the contributor. The contributor handles intentions, claims, branch
updates, pull requests, comments and other public actions. Use
`lean-tauceti-roadmap` to draft a roadmap and `lean-tauceti-review` to review
a roadmap.

## Check the scope

1. Read the current [agent instructions](https://github.com/TauCetiProject/TauCeti/blob/main/AGENTS.md),
   [coordination contract](https://github.com/TauCetiProject/TauCeti/blob/main/COORDINATION.md),
   [README](https://github.com/TauCetiProject/TauCeti) and
   [PR template](https://github.com/TauCetiProject/TauCeti/blob/main/.github/pull_request_template.md)
   at the target revision. Use the upstream rules if they change. Verify the
   local `origin/main` against upstream and record the commit, toolchain and
   Mathlib revision. Resolve stale or unavailable references before claiming
   current coverage.
2. For new mathematics, identify the merged
   [roadmap](https://github.com/TauCetiProject/TauCetiRoadmap), exact section,
   target and prerequisites. Read the conventions, *Needs:*, Checks and
   `Suggested.lean` where present. The roadmap prose determines the intended
   mathematics. Explain any divergence from the prototype. Confirm that
   dependencies are already on main. Keep a prerequisite refactor separate
   and wait for it to land before preparing the dependent change.
3. For improvements to existing code, explain the existing API and the
   proposed change. Identify any expansion of mathematical scope and
   route it through a roadmap. Keep the diff to one topic. This skill's
   code gate covers Lean files under `TauCeti/`. Leave changes to build
   infrastructure, pins and other human-owned files for separate review.

## Compare existing work

Run these examples from the checkout root. Set `skill` to the absolute path
of the installed `lean-tauceti-contribute` directory. Keep notes, probes and
logs in a separate folder. Replace the sample area and names throughout.

```sh
python3 -I "$skill/scripts/dup_search.py" SampleArea sample-bound sampleBound
```

This searches Lean files at local `origin/main` and the Mathlib commit in its
manifest, using `.lake/packages/mathlib`. Search equivalent formulas, synonyms,
private helpers and more general statements too. Read the closest definitions
and check their exact types with `#check @Name`. Record the locations searched,
matches, semantic differences and reuse decisions.

With permission to send those public search terms to GitHub and Forgejo, add
`--online`. It reads shared author refs, intention issues and open PR indexes.
Search results are leads. Inspect the actual PR diffs, newly landed changes and
[board](https://github.com/TauCetiProject/TauCetiRoadmap#coordinating-work-intentions-and-claims).
Check ref expiry and any additional claim namespace in use. The helper
reports unavailable or capped searches as incomplete. Record the gaps,
resolve relevant overlaps with the contributor and repeat the search before
handoff. A clean keyword search cannot establish mathematical novelty.

For substantial new work, prepare a narrow intention draft listing the exact
items and exclusions. Ask the contributor to register and claim it and verify
the assignment. A cooperative author lease, when used, is separate from the
board. Use the same canonical area and deterministic ID for the lease and
target marker. Defer work while an overlapping claim remains unresolved.

## Implement and review

- Write down the proposed statements, the closest existing API and the
  minimal import for each promised use. Ask a reader to reconstruct a
  delicate new definition from the Lean signature and body, then compare
  the reconstruction with the source. Settle discrepancies before working
  through dependent proofs.
- Follow the neighboring headers, namespaces, documentation conventions and
  module boundaries. Read the upstream rules for any Verso module. Preserve
  source guards, lint and axiom checks. Exclude proof holes, extra axioms,
  `native_decide` and local workarounds for resource limits. Update every
  affected caller after a move and remove obsolete declarations and shims.
- Compile changed modules first with `lake build TauCeti.SampleArea.Sample`.
  Test the promised types, defining equations, boundary cases and public
  imports in [external probes](references/review-checklist.md#consumer-probes).
  Keep a failing alternative with its diagnostic in separate notes.
- Apply the [18 checks](references/review-checklist.md) to the finished diff.
  Repeat the affected checks after edits. Record unresolved disagreements
  with the roadmap or its sources. Keep accurate module credits for sources
  and adapted formal proofs, and put the roadmap reference in the PR draft.

## Check the committed candidate

Use the project's existing dependencies and build instructions. Upstream
describes the separate, optional Mathlib and Tau Ceti cache downloads in
[Building](https://github.com/TauCetiProject/TauCeti#building). The gate runs
in the current checkout with its installed Git, Lake and Lean. Reserve it for
one run at a time. Include at least one `consumer*.lean` probe of the public
interface. Use an already committed candidate or obtain authorization
to make that local commit. Report uncommitted changes separately.

```sh
python3 -I "$skill/scripts/gates.py" ../checks/statements.lean ../checks/consumer.lean
```

The gate checks a clean checkout, the changed paths from the merge base with
`origin/main` and the upstream pins. It runs `lake build --iofail`, `lake test`,
`lake lint` and each supplied probe with warnings treated as errors. Keep the
full output outside the checkout. Record the head, upstream revision, probe
hashes and exit status. Require zero exit and a final `PASS` for that head.
A changed candidate or probe requires another run. If a command fails or is
unavailable, identify the missing evidence. Staging CI performs additional
checks.

## Draft and hand off

Prepare `notes.md` outside the checkout. Describe the change, exact roadmap
file and target, deviations, exclusions, sources, tests and open questions.
End with the current template's `Quality pass:` heading and five completed
lines in order. Keep the template labels. After each label give `changed`,
`checked`, `declined` or `n/a`, a dash and the evidence. Use `declined — not run`
when a check was skipped. The helper reads the template from the checkout,
checks the format and writes a draft to standard output.

```sh
python3 -I "$skill/scripts/pr_body.py" SampleArea ../checks/notes.md --target-id sample-bound
```

Add `--intention` with the existing issue number when applicable. For a
change solely to existing work, use `--non-target` in place of `--target-id`
and explain what the change corrects. Use `none` as the area only for
genuinely cross-cutting work. Inspect the output for accurate attribution
and evidence. Give the contributor the proposed title, description,
candidate commit, diff, test results and outstanding checks.

For an existing PR, follow the [review handoff](references/review.md).
