# Tau Ceti Skills 1.0.0-rc.1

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
