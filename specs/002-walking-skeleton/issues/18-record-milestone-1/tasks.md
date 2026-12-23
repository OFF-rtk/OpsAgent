# Tasks: Record milestone 1's spec, plan and the roadmap on `main`

**Input**: [issue 18](https://github.com/OFF-rtk/OpsAgent/issues/18), `specs/002-walking-skeleton/plan.md` (its issue 1).
**Trace**: none, because no existing code changes. **Requirements served**: none; the plan lists this issue as docs only.

The issue's four criteria, in order: **AC1** links, **AC2** decisions, **AC3** roadmap, **AC4** nothing before D-090 changes.

**Tests**: a throwaway script, not committed. It checks this one change against the old `main` (`0397f9a`), so it would
have no use after the merge. It ran on `main` first, where it must fail because the files are missing, then on the branch.
AC4 and the comparison of the decisions' table with its sections hold on the old `main` too: they guard against damage and
cannot fail first.

## Phase 1: Checks first

- [X] T001 Script for AC1 to AC4, outside the repository; run on `0397f9a` and see it fail because the files are missing

## Phase 2: The files

- [X] T002 Merge `m1-walking-skeleton-plan` (tip `0aa597b`) with its commits as they are (AC1 to AC4)
- [X] T003 Read the files against the decisions, the system spec, the drawings' source and GitHub issues 19 to 25
- [ ] T004 Correct what T003 finds: `specs/roadmap.md` names D-087 for a rule that stands in D-086

## Phase 3: Checks

- [ ] T005 Run the script and the working-method tests on the last commit; record the results in the PR
- [ ] T006 Look at the files and the three drawings on GitHub, on the pushed branch; record the result in the PR

## Coverage

| Criterion | Checked by | Done by |
|---|---|---|
| AC1 | T001, T005 | T002 |
| AC2 | T001, T005 | T002 |
| AC3 | T001, T005 | T002 |
| AC4 | T001, T005 | T002 |
