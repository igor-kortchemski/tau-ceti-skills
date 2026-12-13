# Checklist for a Tau Ceti code change

Review the finished diff against the roadmap, the pinned dependencies and
the current [quality template](https://github.com/TauCetiProject/TauCeti/blob/main/.github/pull_request_template.md).
Include private helpers. For each issue record the file, declaration and
smallest example or source passage that explains it.

## Proofs

1. **Unfolding.** Inspect `show`, `change`, `erw` and `rfl` across coercions and
   wrappers. Prefer a named equation or application lemma when callers need
   the same fact.
2. **Repeated steps.** Factor out duplicated calculations and general facts
   hidden inside a `have`. Keep steps that only serve this proof private.
3. **Fragile rewrites.** Isolate the mathematical identity that drives a long
   rewrite chain. Try a short proof with the normal simplifier or a
   suitable arithmetic tactic.
4. **Length.** Check the final 50-line bound, including obligations inside
   definitions and instances. Split long proofs at mathematical stages.
   Explain any remaining exception in Q5.

## Interface

5. **Placement.** For each reusable result, name its nearest sibling,
   required imports and earliest appropriate module. Check for cycles.
6. **Defining properties.** Try to construct and consume each new object
   through the public API. Give a defining equation or characterization
   where direct reduction is unavailable. Test the next intended use.
7. **Normal forms.** Test a natural application, membership or projection
   goal with plain `simp`. Check that a new simplification rule has a
   predictable direction and terminates with existing rules.
8. **Canonical API.** After moving or replacing a result, update all callers.
   Remove duplicate names, aliases and obsolete forwarding modules.

## Reuse and generality

9. **Search by meaning.** Compare defining formulas and more general
   results in pinned Mathlib, Tau Ceti main and open contributions. Check
   empty inputs, tie breaking and endpoints. Repeat after changing the base.
10. **Wrappers.** Try the simpler existing interface from the advertised
    import. If a combined result is necessary, exercise both projections
    and explain the dependency that prevents separate use.
11. **Weakest practical setting.** Match assumptions to the operations used
    and conventions upstream. Test a weaker class where possible. If a
    reusable lemma needs stronger hypotheses, investigate generalizing that
    lemma in its own module. Explain any resulting scope question.

## Documentation and imports

12. **Exact wording.** Compare every docstring with the final signature,
    including quantifier order, directions of implications and endpoints.
    Test a boundary case against the prose.
13. **Overview.** Reconcile module summaries and lists of results after
    edits, renames and moves. Put proof narration in comments.
14. **Credits.** Check every source at the cited page, theorem or equation.
    Identify any closely adapted formal proof by file and declaration.
15. **Names.** Follow the neighboring namespace and suffix conventions.
    Try dot notation with the first explicit argument where appropriate.
16. **Import surface.** Trim redundant imports, separate public dependencies
    from proof-only ones and rerun each narrow consumer after changes.

## Quality evidence

17. **Hypotheses.** Read `#check @Name` for each theorem, and inspect section
    variables, instances and examples. For Q3 distinguish assumptions
    dropped, derived from other premises, necessary to state the result, or
    retained with a counterexample. Verify that each witness satisfies every
    other premise and falsifies the conclusion. Needing an assumption in one
    proof leaves the logical question open. Mark unresolved cases `declined`
    and explain.
18. **Final reconciliation.** Give Q1 the Mathlib reuse results, Q2 the
    formulas compared on main and in open PRs, Q3 the actual evidence,
    Q4 the section binder audit and Q5 the checked proof lengths. Align
    all claims with the committed code. For a missed check give its status
    explicitly.

## Consumer probes

Keep probes outside the checkout. Use separate files for each advertised
import so that an extra import cannot hide a missing instance. Start
`consumer*.lean` files directly with `module` and the promised `TauCeti`
import, followed immediately by an `example`, `#check` or `#synth`. Give the
gate at least one such file. Keep extra imports, comments and option changes
out of these short probes. The gate checks this format and Lean elaboration.
Read each probe to confirm that it actually exercises the promised interface
and would catch the anticipated error.

Here is a synthetic probe for a module promising a binary operation on
natural numbers, a zero law and a simplification rule. Adapt the names and
types to the actual interface.

```lean
module
import TauCeti.SampleArea.Sample

example : ∀ n : Nat, Sample.combine n 0 = n := Sample.combine_zero
example (n : Nat) : Sample.combine n 0 = n := by simp
```

A zero law alone is also true of the first projection. Test the mathematical
specification independently. For addition, the input `(2, 3)` distinguishes
it from that projection. Add a check of the promised result `5` using the
appropriate public evaluation lemma. For structures, test construction and
a downstream use of a field. For a promised instance include `#synth`. Keep
implementation and unfolding checks separate, and record any roadmap Checks
that require a larger example or remain untested.
