# Implementation Plan: [FEATURE NAME]

**Status**: draft <!-- After the developer's yes: "approved by the developer, YYYY-MM-DD". Other sessions read this line. -->
**Branch**: `[branch]` | **Base commit**: `[sha]` | **Date**: [DATE]
**Spec**: `spec.md` | **Trace brief**: `research.md`

## Summary

[The primary requirement, and the technical approach that follows from the trace brief]

## Technical Context

<!-- From the repository and the trace brief, not from assumption. Mark unknowns NEEDS CLARIFICATION. -->

**Language/Version**: [...]
**Primary Dependencies**: [...]
**Storage**: [... or N/A]
**Testing**: [test framework and how tests run]
**Target Platform**: [...]
**Constraints**: [project rules that limit the design: cost, environments, data handling]
**Scale/Scope**: [...]

## Constitution Check

*Gate: checked before design and again after it. A FAIL needs a Complexity Tracking row or a change.*

| Article | Before design | After design | Note |
|---|---|---|---|
| I. Spec First | | | |
| II. Resolve From Evidence | | | |
| III. Trace Before Plan | | | citation check result |
| IV. No Forbidden Action | | | |
| V. Evaluate Behaviour Changes | | | |
| VI. Privacy | | | |
| VII. Test First | | | |
| VIII. Simplicity | | | |
| IX. The Developer Starts and Accepts | | | |
| X. On GitHub, As the Bot, Reversible | | | |

## Design

<!-- How each requirement is met, reusing existing code paths first (Article VIII). Cite the trace
     brief for the current behaviour being changed. -->

| Requirement | Change | Current behaviour (from research.md) |
|---|---|---|
| FR-001 | [what changes, where] | [claim and citation] |

## Test Approach

<!-- Every acceptance scenario gets at least one test, written first, that fails for the reason the
     spec describes (Article VII). A scenario that cannot be tested automatically says why and how it
     will be checked instead. -->

| Scenario | Test type | Test file | Why it fails before the change |
|---|---|---|---|
| US1/AS1 | [unit, integration, end-to-end] | `[path]` | [...] |

## Project Structure

### Documentation (this milestone)

```text
specs/[NNN-name]/
├── spec.md          specify, clarify
├── checklists/      checklist (agent-ticked, citing the spec)
├── research.md      plan, phase 0: trace brief
├── plan.md          plan, phase 1
├── data-model.md    plan, only if relevant
├── contracts/       plan, only if relevant
├── quickstart.md    plan, only if relevant
└── issues/<issue>-<slug>/
    ├── research.md  run: trace brief, when existing code changes
    └── tasks.md     run: tasks (append-only)
```

### Source Code (files this change touches)

```text
[real paths only: files created or edited, and tests]
```

## Issues

<!-- The first issue puts this plan, the spec, the decisions and the diagram on `main`; the others depend on it.
     Product code: a person can review the PR in about 30 minutes, or split the issue (D-089). -->

| # | Issue | Serves | Depends on | Size |
|---|---|---|---|---|
| 1 | Record the spec and plan on `main` | - | - | docs only |

### [N]. [Issue title]

- **What**: [what and why]
- **Acceptance**: [criteria a test can check, one "must not" among them]
- **Production verification**: [what the developer checks after the merge]
- **Labels**: `type:[...]`, `area:[...]`

## Risks

- [What could break, who it affects, how the tests or checks catch it]

## Complexity Tracking

> Fill only when the Constitution Check has a FAIL that is justified.

| Exception | Why needed | Simpler alternative rejected because |
|---|---|---|
| | | |
