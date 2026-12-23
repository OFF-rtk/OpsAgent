# Tasks: Backend project and checks on every PR

**Input**: [issue 20](https://github.com/OFF-rtk/OpsAgent/issues/20) with its comment of 2026-12-23,
`specs/002-walking-skeleton/plan.md` (its issue 3), D-066, D-068, D-081, D-094, D-096.
**Trace**: none, because no existing product code changes. The working-method tests, which had only run on Windows, were
run on Linux first (the plan's risk): all 442 passed.
**Requirements served**: FR-012, FR-013 (both in part; issue 25 finishes FR-012).

The issue's criteria, in order: **AC1** health page, **AC2** missing setting, **AC3** module border, **AC4** CI, **AC5** a
red PR. **AC6** is the developer's comment: `run` step 8 names the checks that must pass.

## Phase 1: Setup

- [X] T001 `backend/pyproject.toml`, `backend/uv.lock`, an empty package, and the tools of D-081 with their rules
- [X] T002 `compose.yaml` with the database only, open to this computer only

## Phase 2: Tests first

- [X] T003 [P] [US4] US4/AS3 (AC2) in `backend/tests/test_settings.py`: each setting removed in turn, and no value shown
- [X] T004 [P] [US4] AC1 in `backend/tests/test_health.py`, with a database for each test from `backend/tests/conftest.py`
- [X] T005 [P] [US4] The database scripts, with the real command, in `backend/tests/test_migrations.py`
- [X] T006 [P] [US4] AC3 in `backend/tests/test_borders.py`: a wrong import added to a copy fails. The rules are part of
  T001, so this one passes at once; it is seen to fail with the rules taken out
- [X] T007 [P] [US4] AC4 in `.github/scripts/test_ci_workflow.py`: every PR, one job per check, read-only, no key
- [X] T008 [P] AC6 in `.claude/skills/opsagent-sdlc/tests/test_skills.py`: the names in `run` are the jobs of `ci.yml`

## Phase 3: Implementation

- [X] T009 [US4] `backend/src/opsagent/settings.py` (FR-012)
- [X] T010 [US4] `backend/src/opsagent/records/database.py` and the health page in `backend/src/opsagent/api.py` (FR-012)
- [X] T011 [US4] `backend/alembic.ini`, `backend/migrations/` with an empty first script
- [X] T012 [US4] `.github/workflows/ci.yml` (FR-013, D-096)
- [X] T013 Step 8 of `.claude/skills/opsagent-sdlc/skills/run/SKILL.md`
- [X] T014 `.claude/knowledge-base.md` and `.claude/sdlc.md`, where they say that there is no code and no CI yet

## Phase 4: Checks

- [X] T015 [US4] The API by hand: start, health page, database stopped and started again
- [X] T016 [US4] The key search finds a planted key, in a throwaway repository
- [ ] T017 [US4] US4/AS4 (AC5): a throwaway PR with a broken test, shown red, then abandoned
- [ ] T018 All checks on the last commit; the results go in the PR

## Coverage

| Criterion | Checked by | Done by |
|---|---|---|
| AC1 | T004, T015 | T010 |
| AC2, US4/AS3 | T003 | T009 |
| AC3 | T006 | T001 |
| AC4, FR-013 | T007, T016, T018 | T012 |
| AC5, US4/AS4 | T017 | T012 |
| AC6 | T008 | T013 |
