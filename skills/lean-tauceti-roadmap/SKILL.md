---
name: lean-tauceti-roadmap
description: Prepare or revise a Tau Ceti roadmap locally. Use for mathematical scope, supplier contracts, README layers, Lean prototypes, checks, a draft pull request description or responses to a review of the author's roadmap.
license: CC-BY-4.0
---

# Prepare a Tau Ceti roadmap

The author chooses the mathematical scope, reads the final text, files the
pull request and handles all public actions. Prepare the local files, evidence
and drafts. Leave pushes, claims, comments, labels and thread resolution to
the author. To assess another author's roadmap, use `lean-tauceti-review`.

## Establish the base and scope

1. Read the upstream [README](https://github.com/TauCetiProject/TauCetiRoadmap#writing-a-roadmap),
   [AGENTS.md](https://github.com/TauCetiProject/TauCetiRoadmap/blob/main/AGENTS.md)
   and [contribution guide](https://github.com/TauCetiProject/TauCetiRoadmap/blob/main/CONTRIBUTING.md)
   at the target revision. Follow the current guidance if it has changed.
   Read the linked roadmap discussion and nearby merged examples where
   accessible. Record the current upstream `main` commit, toolchain and
   dependency revisions from the manifest. Work in a local checkout at
   those pins. If only a snapshot is available, identify it and flag its
   freshness as unverified. Recheck the base and its rules before handoff.
2. Name the central objects, intended users and theorems each user needs.
   Test the proposed generality against a specific application. For example,
   if a user needs the probability that two fair bits agree, knowing each
   marginal law leaves that probability undetermined. Independent fair bits
   agree half the time and identical bits always agree. Identify the joint
   assumptions needed by the application.
   Flag scope choices for the author before committing to an interface.
3. Search by object, construction, aliases and theorems used in the proof.
   Include active and completed roadmaps, open roadmap changes, pinned
   Mathlib and Tau Ceti, active implementation work, open Mathlib changes,
   relevant Lean Zulip discussions and other formalizations. Include the
   author's own work. Inspect hits at the declaration or section. Record
   inaccessible sources and the limits of each search.
4. Assign each object a home. Reuse an existing interface, cite a supplier,
   or explain the boundary where two approaches differ. Specify a comparison
   map or equivalence when consumers need to pass between them. Follow
   Mathlib's vocabulary and active design decisions. Apply the inactivity
   rule to the proposed API of an open Mathlib PR. After six months without
   substantive development or review, treat that API as prior work. Mechanical
   rebases do not reset this period. Give missing pieces explicit targets
   here or in the relevant supplier. Keep the work actionable in Tau Ceti
   even when a related Mathlib change is open. Leave any decision to adopt
   Tau Ceti material in Mathlib to Mathlib.
5. Read each source at the claim. Record edition, theorem, equation or page,
   and for code the revision, path and declaration. For a port, follow
   [upstream's coordination steps](https://github.com/TauCetiProject/TauCetiRoadmap#porting-existing-work).
   Seek author agreement through the human contributor. If coordination
   proves impossible, flag the licence check and Lean Zulip discussion needed
   before reusing code. Describe the mathematics so it can be implemented
   independently. Keep any source-file
   mapping secondary. Paraphrase references and keep source copies outside
   the public draft.

## Write the specification

The roadmap's `README.md` governs the requested mathematics. Use
`TauCetiRoadmap/<Area>/` for an active roadmap. For a revision, preserve the
published section numbers, unaffected targets and references. When a move is
necessary, update every affected citation in the same proposed change.

- Start with `# Roadmap: <title>` and `**Summary.**`. Give the main objects,
  results with hypotheses, the interfaces exchanged with two to five nearby
  roadmaps or library areas, and a short guide to the layers. A longer guide
  can go under `## How to read the build`.
- In `## Conventions`, pin the carriers, normalizations, ranges, coercions,
  boundary values and meanings of overloaded terms. Include enough basic API
  to construct and use every new object. State the final intended generality.
- Use `## Layer k: <title>` in dependency order. Break large layers into
  individually usable sections such as `### 2.3 Composition`. State the
  target, hypotheses and conclusion in full. Give the proof route, naming
  the bridge to the previous layer. Promote a step to a target when another
  layer must cite or implement it. Assign all in-scope work to a layer.
- End each section's specification with a separate `*Needs:*` paragraph
  before its Checks. Give one per target if the inputs differ. Use actual
  section IDs and one chosen route. Tooling reads the whole paragraph.
  Keep forward pointers, alternatives, consumer notes and exclusions
  outside it, separated by a blank line. Scope any layer-level
  `Dependencies` block to its users and check what sections inherit.
- Include a Check where a computation or non-example distinguishes a sound
  definition from a plausible mistake. Add worked examples and downstream
  users where useful. Finish with
  `## Scope and ownership`, `## Exact supplier contracts` with a
  `### From <Area>` subsection per supplier, then `## References`.
  For each contract identify the exact upstream item, the inputs that
  satisfy its hypotheses, the output used and any adaptation. If a necessary
  result belongs in another roadmap, include that supplier edit in the
  proposed change and cite it. Flag changes outside the authorized file scope.

For example, a synthetic section depending on its own first layer, a library
result and a supplier might end as follows.

```markdown
*Needs:* §1.1; Mathlib Finset.sum_range_succ; SampleSupplier §2.3.

**Check.** With an empty range the sum is zero. At length one it is the
first term. Summing through the upper bound inclusively would already
include a term at length zero.
```

End a run of library or external references with `;` before switching
sources. A bare section number can extend the preceding supplier's list.
Cite a whole layer only if every section in it is needed. Walk the dependency
graph across roadmaps to rule out cycles. Split a section when just its
final assertion depends on a later result.

For a top-level roadmap add `metadata.toml` with a single primary arXiv
math subject class. Apply [Filing a roadmap](https://github.com/TauCetiProject/TauCetiRoadmap#filing-a-roadmap)
to the mathematics itself. Include `core = true` for a core area and omit
the key elsewhere. For example, a number theory roadmap includes both
`topic = "math.NT"` and `core = true`. A queueing roadmap can use
`topic = "math.PR"` and omit `core`. Sub-roadmaps inherit their parent's
metadata. When settled, list the import modules in `facades`.
Check ID uniqueness in both `TauCetiRoadmap/` and `Completed/`. Preserve IDs
through archival and use an explicit `id` to resolve collisions. Leave the
generated roadmap lists, issue-template menus and root Lean import file alone.

For a revision, [classify changed fingerprints](references/roadmap-checks.md#classify-existing-sections)
in a new `goals/fingerprint-changes/NAME.toml`. Check the effect of changes to
conventions and signatures even on sections whose text stayed the same.

## Prototype and inspect the interfaces

Use `Suggested.lean` or embedded Lean. Open the file with the standard note
that the README is definitive and the signatures illustrate the design.
Prototype every headline that can be stated and the interfaces other layers
consume. Where a carrier is missing, name it and its supplier in the README
and identify exactly what could not be prototyped.

- Import implemented APIs through individual `TauCeti.*` modules. For a
  prototype imported from another roadmap, explain why and identify its
  section. Match a local copy to its cited revision and label adaptations.
- Give definitions and data instances concrete bodies. Use `sorry` for
  unproved theorem targets. Document any admitted proof or propositional
  instance used by a definition and trace which consumers rely on it.
  Avoid empty `Prop` fields and predicates with an admitted body. Write out
  instance assumptions as binders. Type ambiguous indices explicitly.
- Label proved sanity lemmas as checks. A statement already discharged by
  an import, unfolding or another item can serve as an example.

Run the relevant checks from the repository root with its pinned dependencies
available. Use a disposable isolated environment for third-party code, including
supplier simulations. Keep personal files, credentials, the network and writable
shared caches out. Replace the illustrative area and module with the actual names.

```sh
lake build TauCetiRoadmap.MyArea.Suggested
lake env lean -DautoImplicit=false TauCetiRoadmap/MyArea/Suggested.lean
lake build
```

Repeat the focused check for every affected file and complete embedded
example. Keep probes outside the submission. A first probe imports only
the pinned library modules and checks each claimed existing name with
`#check @Name`. Try `inferInstance` there before proposing a new instance.
A second probe imports the built prototype and inspects its declarations.
Adapt this synthetic example and run it with `lake env lean -DautoImplicit=false`
followed by the probe path.

```lean
import TauCetiRoadmap.MyArea.Suggested
set_option pp.numericTypes true
set_option pp.funBinderTypes true
#check @TauCetiRoadmap.MyArea.sumBound
#print axioms TauCetiRoadmap.MyArea.weight
example : ∀ (n : ℕ) (f : ℕ → ℝ) (c : ℝ),
    (∀ i, f i ≤ 0) → (∑ i ∈ Finset.range n, f i) + c ≤ c :=
  @TauCetiRoadmap.MyArea.sumBound
```

## Check the draft

Run both the build and the [Goals workflow](references/roadmap-checks.md#check-the-proposed-merge)
on the proposed merge with the recorded base. Record the merge, its parents
and its pins. Mark any checks on the draft alone as provisional and identify
local edits beyond the candidate commit. Keep the results for the author.

1. **Hypotheses.** Compare assumptions by implication with each source.
   Test missing conditions with witnesses. Explain any extra restriction.
   Require existence for a new predicate and a characterization for a
   parameter standing in for a construction.
2. **Ownership.** Revisit overlaps and check each supplier contract at
   the exact revision. Include all assumptions needed by the consumer.
3. **Recompute.** Evaluate each Check and example on the literal definitions.
   Try both intended and plausible wrong variants. Test zero, endpoints,
   empty sets and low dimensions wherever allowed, including claims in prose.
4. **Reachability.** Trace each route backwards to existing declarations or
   earlier targets. Reconcile `*Needs:*`, inherited inputs, layers and
   contracts. [Inspect the parsed inputs](references/roadmap-checks.md#inspect-the-dependencies)
   and compare the affected sections with and without open suppliers.
5. **Agreement.** Compare overview, numbered item and prototype for every
   promised conclusion, including quantifier order, constants and signs.
6. **Elaboration.** Read the printed binders, coercions, instances and
   grouping of notation. Check for natural-number division and truncated
   subtraction, totalized operations and indices inferred in an unintended
   type. [Trace axioms by module](references/roadmap-checks.md#trace-axioms-by-module)
   and verify any claimed independent proof with `#print axioms`.
7. **Sources.** Check locators at the claim and explain any generalization
   beyond the cited result. Mark unavailable material in the handoff.
8. **Durable prose.** Keep review history, PR numbers and temporary status in
   the description or local notes. Remove ambiguous promises of future work.
9. **Diff.** Check the committed diff against the target base plus all staged,
   unstaged and untracked files. Explain every changed roadmap.
10. **Handoff.** Match the description to the exact draft. Report the build
    environment and what remains unchecked, including any combined build with
    an open supplier. A combined build covers only that combination.

## Return to the author

Give the author a draft description with scope, affected areas and reasons,
dependencies, check results, open questions and an accurate AI disclosure.
Use confirmed model names and actual roles. Identify gaps for the author to
fill. Keep open suppliers in the description's `<!-- depends-on -->` block
as unchecked entries with their real references, closed by
`<!-- /depends-on -->`. Review the description whenever a supplier changes.

For a revision, start from the diff and prior findings. Recheck changed
interfaces and all their consumers. Repeat the full audit after a change of
pin, scope or carrier. Draft a point-by-point reply with evidence for each
agreement or disagreement and a `:robot:` marker for AI assistance. Cover
every thread. Flag disagreements, uncertainties and requests for another
look so the author can leave those threads open. Under
[upstream's review workflow](https://github.com/TauCetiProject/TauCetiRoadmap/blob/main/CONTRIBUTING.md#the-review-workflow-labels)
the author uses `awaiting-review` on opening and after a complete response,
keeping `awaiting-author` during partial revisions. Leave decisions, thread
resolution, label changes and all posting to the author.
