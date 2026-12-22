# Tau Ceti Skills

**1.0.0-rc.2** · An independent set of Lean skills for people contributing
to [Tau Ceti](https://github.com/TauCetiProject/TauCeti) and its
[roadmap](https://github.com/TauCetiProject/TauCetiRoadmap).

| Task | Skill | What you get |
| --- | --- | --- |
| Draft a roadmap | [lean-tauceti-roadmap](skills/lean-tauceti-roadmap/SKILL.md) | Scope, dependencies, mathematical checks, suggested Lean interfaces and a draft description |
| Review someone else's roadmap | [lean-tauceti-review](skills/lean-tauceti-review/SKILL.md) | A review tied to a specific revision, evidence and a comment draft for the human reviewer |
| Implement a merged target or improve existing code | [lean-tauceti-contribute](skills/lean-tauceti-contribute/SKILL.md) | Duplicate leads, an [18-item checklist](skills/lean-tauceti-contribute/references/review-checklist.md), consumer probes, build evidence and a PR draft |

The skills prepare work locally. The human contributor handles claims, branch
updates, filing, labels and review decisions. The package has no push, posting
or merge helpers. Check the current
[roadmap contribution guide](https://github.com/TauCetiProject/TauCetiRoadmap/blob/main/CONTRIBUTING.md)
and [coordination rules](https://github.com/TauCetiProject/TauCeti/blob/main/COORDINATION.md)
at the revision you work on. Upstream guidance takes precedence.

## Install

Each skill stands alone. No other skills package, worker launcher or provider
configuration is required. Copy the desired directories from `skills/` into
your host's skill directory, preserving the scripts, references and metadata.
A user-level installation keeps the target checkout clean.

From the package root, this example uses Claude Code. For a project-local
Codex installation, use the project's `.agents/skills` as the destination
and keep those local files out of the proposed change. The example stops
when a destination already exists.

```sh
(
  set -eu
  dest="$HOME/.claude/skills"
  mkdir -p "$dest"
  for skill in skills/lean-tauceti-*; do
    test ! -e "$dest/${skill##*/}"
    cp -R "$skill" "$dest/"
  done
)
```

Reload the session and name the skill in your request. For example, ask
`lean-tauceti-review` to read a supplied patch, check the use of an empty
sum in the proposed interface and draft a comment with the smallest failing
example. Specify the files, permitted checks and network limits. The
[review workflow](skills/lean-tauceti-review/SKILL.md#check-prototypes-in-isolation)
explains how to handle untrusted code.

## Check a roadmap

The drafting and review skills each include the same [roadmap checks](skills/lean-tauceti-roadmap/references/roadmap-checks.md).
Record the current upstream `main` and the proposed revision. Check the
topic and `core` metadata, inspect parsed dependencies and run the Goals
checks on a test merge. The examples include a shell block for the upstream
scripts and a Lean probe for tracing axioms through instances and definitions.

For example, extending a result from positive indices to all natural indices
adds a proof obligation at zero. Check the changed section and its subitems
for the required `strengthened` classification even if the Lean prototype
builds. Leave the classification of an existing PR to its author.

## Check a code change

The [contribution workflow](skills/lean-tauceti-contribute/SKILL.md) gives
commands and an example consumer. The Python helpers need Python 3.11+.
For repository checks use Git, the upstream toolchain, Lake and the matching
dependencies in a trusted checkout. Keep probes, logs and notes outside it.

| Helper | Inputs and limits |
| --- | --- |
| [dup_search.py](skills/lean-tauceti-contribute/scripts/dup_search.py) | Searches local `origin/main` and the pinned Mathlib revision. Opt-in `--online` sends the area and terms to public indexes. Compare candidate statements by hand. |
| [gates.py](skills/lean-tauceti-contribute/scripts/gates.py) | Runs the build, tests, lint and external probes on a clean committed Lean change. At least one `consumer*.lean` file must exercise an ordinary public import. Inspect the probes for coverage. |
| [pr_body.py](skills/lean-tauceti-contribute/scripts/pr_body.py) | Reads the checkout's PR template, validates five quality answers and prints a draft. The contributor verifies each answer. |

The git remote named `origin` must represent the intended upstream base for
these checks. A local tracking ref can be stale. Review the current base
before a handoff. Lake can execute project code and fetch missing dependencies.
A local pass covers only the tested inputs. Upstream CI and review remain
separate.

## Offline tests

```sh
python3 -B -m unittest discover -s tests -v
```

The suite uses disposable Git repositories, stand-ins for Lake and the
upstream roadmap scripts, and simulated search responses. With a matching
Lean toolchain already on disk, also run
`python3 -B tests/smoke_lean.py /path/to/toolchain/bin`. This builds a small
dependency-free library and checks that a client can use the exported
theorem and cannot reach its private helper. It also runs the roadmap axiom
probe on two synthetic prototypes, with and without Lean's `module` header.
It exercises Lean and Lake,
without running the full upstream project or its linters.

See the [release notes](RELEASE_NOTES.md) and [attribution](ATTRIBUTION.md).
Instructions use [CC BY 4.0](LICENSE). Python scripts and tests use
[Apache-2.0](LICENSES/Apache-2.0.txt).
