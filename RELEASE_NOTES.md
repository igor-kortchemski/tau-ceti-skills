# Tau Ceti Skills

## 1.0.0-rc.2

The roadmap and review skills now check `core` metadata, parsed dependencies
and classifications for changed section fingerprints. Reviews pair the PR
head with the current upstream `main`, test the proposed merge in isolation and
revisit suppliers even when the head stays unchanged. Each skill ships a
standalone [guide](skills/lean-tauceti-roadmap/references/roadmap-checks.md)
with a test-merge example and a Lean probe that lists axiom dependencies
across namespaces.

The [offline tests](tests/test_roadmap.py) exercise the shell example on
a temporary merge with stand-in scripts. The [Lean smoke test](tests/smoke_lean.py)
checks seven declarations in each of two module formats, including an
instance that depends on an admitted theorem and a named replay of an
anonymous example.

The six commands were also checked locally with upstream
[roadmap scripts](https://github.com/TauCetiProject/TauCetiRoadmap/tree/26ee371b7f48b0e770047330b3f6b29dee00f8c8/.github/scripts)
on synthetic merges. The fingerprint check rejected an unclassified change
and accepted the corresponding `strengthened` entry. These checks cover
neither hosted CI nor a full upstream build. All public actions remain with
the human contributor or reviewer.

## 1.0.0-rc.1

The first candidate includes local roadmap drafting, review preparation and
code contribution workflows. Human contributors decide what to submit.
The package includes no automated publishing or review-fix pushes.

The contribution tools search for duplicate leads, check an exact local
revision with Lake and render a draft from the upstream quality template.
The build check requires a narrow public consumer probe and rejects a file
that stops at the import.

The [offline tests](tests/test_contribute.py) use synthetic repositories and
service responses. An optional [Lean smoke test](tests/smoke_lean.py) covers
a real public import and five rejection cases. The full upstream build and
online forge queries are outside these tests.
