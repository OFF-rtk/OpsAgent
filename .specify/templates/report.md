# Hand-off Report: [FEATURE NAME]

**Issue**: [owner/repo#N] | **Branch**: `[branch]` (local only, not pushed)
**Base commit**: `[sha]` ([base branch], [date]) | **Head commit**: `[sha]` | **Date**: [DATE]

## How to test it

<!-- A manual run-through from the P1 scenarios, at most 10 steps: where to go, what to set, what you
     should see, and one "must not" case. -->

1. [...]

## Decisions the agent made

<!-- Every judgement the agent made without asking (core Article IX). Assumptions first: those are
     the ones to overturn if wrong. One line each, with its evidence. -->

| Kind | Decision | Evidence |
|---|---|---|
| agent assumption | [...] | [why; revisit] |
| agent-resolved | [...] | `[path:line]` / D-## |
| spec fixed (checklist / analyze) | [...] | CHK### / finding ID |

## What changed

<!-- Plain language first (what a user or the business will notice), then the files. -->

[Two to four sentences]

| File | Change | Requirement |
|---|---|---|
| `[path]` | [what and why] | FR-### |

## Acceptance scenarios and how each is covered

<!-- One row per scenario in spec.md. Every scenario has a test, or says why it cannot be tested
     automatically and how it was checked instead (core Article VII). -->

| Scenario | Test (file and name) | Failed first? | Passes now? | Other evidence |
|---|---|---|---|---|
| US1/AS1 | `[path]` > [test name] | yes, [reason] | yes | |

## Checks run

<!-- Every project check and gate, with the exact command, when it ran, on which commit, and the
     result. A check that was not run says why. -->

| Check | Command | Commit | Result |
|---|---|---|---|
| [name] | `[command]` | `[sha]` | [pass / fail: summary] |
| Final gate | [skill or command] | `[sha]` | [result, findings answered] |

## Commits

<!-- git log --oneline <base>..HEAD, oldest first. -->

- Base: `[sha]` [subject]
- `[sha]` [subject]

## Checked by the developer

<!-- Everything the agent could not access or run itself, handed over in for-developer/: one row per
     item, with its result and date (core Article IX, "No access"). -->

| Item | File | Result | Date |
|---|---|---|---|
| [what it proves] | `for-developer/01-….sql` | [pass: figures] | [date] |

## Known limits

<!-- Only limitations the developer declared (evidence.md "Accepted limitations"): what, why it can't
     be checked, declared by whom and when. Plus open non-blocking questions. The agent never puts an
     item here on its own. -->

- [...]

## Review notes

<!-- What the developer should look at first, decisions made along the way (with where they were
     recorded), and anything that surprised the trace. Pushing and the pull request are the
     developer's. -->

- [...]
