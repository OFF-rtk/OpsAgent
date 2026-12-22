# Implementation Plan: [FEATURE NAME]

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
| II. Mark Unknowns | | | |
| III. Trace Before Plan | | | citation check result |
| IV–VI. Project articles (one row each) | | | |
| VII. Test First | | | |
| VIII. Simplicity | | | |
| IX. Humans Decide | | | |
| X. Local and Reversible | | | |

## Before-plan Check

<!-- Only if the project defines one (project.json "beforePlan"). Name it, say whether it applied
     to this change and why, and record its result. Otherwise: "Not defined for this project." -->

[Check name]: [applied | not applicable because ...]. Result: [...]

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

### Documentation (this feature)

```text
[specsDir]/
├── intake.md        prepared input
├── spec.md          specify, clarify
├── checklists/      checklist (human-ticked)
├── research.md      plan, phase 0: trace brief
├── plan.md          plan, phase 1
├── data-model.md    plan, only if relevant
├── contracts/       plan, only if relevant
├── quickstart.md    plan, only if relevant
├── tasks.md         tasks, converge (append-only)
├── evidence.md      implement: test and check runs
├── review-fixes.md  fix stage, if any
└── report.md        finish
```

### Source Code (files this change touches)

```text
[real paths only: files created or edited, and tests]
```

## Risks

- [What could break, who it affects, how the tests or checks catch it]

## Complexity Tracking

> Fill only when the Constitution Check has a FAIL that is justified.

| Exception | Why needed | Simpler alternative rejected because |
|---|---|---|
| | | |
