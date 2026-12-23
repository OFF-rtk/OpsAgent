# Tasks: Correct five gaps in the `run` and `start` skills

**Input**: [issue 27](https://github.com/OFF-rtk/OpsAgent/issues/27), a follow-up to issue 4 of `specs/001-working-method/plan.md`.
**Trace**: none, because no existing code changes. **Requirements served**: none; milestone 0 has no spec.

The issue's six criteria, in order: **AC1** `FETCH_HEAD`, **AC2** proof for a milestone's first issue, **AC3** ticking,
**AC4** "no checks reported", **AC5** kind of merge, **AC6** length.

**Tests**: AC1 gets a lasting test over every skill. AC2 to AC5 are wording, which no test can judge: they are read against
what git and `gh` really do. AC6 is a line count against `main`.

## Phase 1: Test first

- [X] T001 [AC1] Test in `.claude/skills/opsagent-sdlc/tests/test_skills.py`: a block that uses `FETCH_HEAD` fetches `main` before it; see it fail for `run` only

## Phase 2: The skills

- [X] T002 [AC1] Fetch `main` in the block of step 7 in `skills/run/SKILL.md`
- [X] T003 [AC2, AC3, AC4] Steps 3 and 8 of `skills/run/SKILL.md`
- [X] T004 [AC5] Step 3 of `skills/start/SKILL.md`

## Phase 3: Checks

- [X] T005 [AC1] Old and new commands of step 7, side by side in a throwaway repository
- [X] T006 [AC4, AC5] What `gh pr checks` and `git merge` do, seen for real
- [X] T007 [AC6] Line counts, and the working-method tests on the last commit; record the results in the PR

## Coverage

| Criterion | Checked by | Done by |
|---|---|---|
| AC1 | T001, T005 | T002 |
| AC2, AC3 | reading | T003 |
| AC4 | T006 | T003 |
| AC5 | T006 | T004 |
| AC6 | T007 | T002 to T004 |
