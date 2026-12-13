# Preparing a local response to code review

1. Record the live PR head and the exact revision the previous checks
   covered. Read the current rubric threads, including edits. Follow
   [the review contract](https://github.com/TauCetiProject/TauCeti/blob/main/COORDINATION.md)
   for the reviewer's identity and scoreboard metadata. Match the metadata
   head to the live commit. Missing, stale or conflicting evidence leaves the
   review unresolved.
2. Check the [live queue](https://github.com/TauCetiProject/TauCeti/blob/main/AGENTS.md#after-admission)
   and the latest status comment for that revision. Once admitted, the
   approved revision is the one the queue processes. Keep later changes for
   a separate follow-up after landing. Check the actual landed content on
   main, including any queue repairs.
3. Group findings by cause. Reproduce the issue against the reported commit
   and narrowest relevant import. For a valid finding, prepare a focused
   local change and run the [checklist](review-checklist.md) on the final
   diff. Recheck scope, callers, reuse, documentation and the quality answers.
   Run the gate on the new commit and distinguish checks run from those
   still pending.
4. For a disputed finding, draft a reply with the claim, exact declaration,
   evidence and proposed resolution. For contradictory requests, link both
   threads and identify the conflicting wording, rubric and round. Try both
   alternatives and show the incompatibility. Preserve valid fixes that
   address other findings.
5. Give the contributor the revisions, patch, evidence, revised PR text and
   reply drafts. Flag a moved remote head, a conflict with another candidate
   or uncertain queue state before any branch update. The coordination
   contract requires a lease against the branch tip observed before work
   began, and create-only semantics for a new branch. A stale lease requires
   reconsidering the current branch. Leave all public actions and decisions
   about closure to the contributor.

The author's `self-tested` label has CI consequences. Report partial or failed
verification explicitly and refer to the current
[label policy](https://github.com/TauCetiProject/TauCeti#changing-labels-by-comment).
A local gate result covers only the code and probes identified in its record.
