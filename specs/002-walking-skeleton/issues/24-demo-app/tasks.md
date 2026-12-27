# Tasks: Demo app, one page with the chat window (#24)

**Input**: issue #24, `specs/002-walking-skeleton/spec.md` (FR-011, FR-012, US4/AS3) and `plan.md`, issue 7.
**Trace**: none. The app is new code; the only existing thing changed is the list of CI jobs.

AC1 to AC5 are the issue's five acceptance criteria, in order.

## Phase 1: Setup

- [ ] T001 The project `demo-app/` with its own lock file, and an empty app so that tests can fail for the right reason (D-094)

## Phase 2: Tests first (write, see them fail)

- [ ] T002 [US1] AC1 a proof that fits only the chosen customer, in `demo-app/tests/test_page.py` (FR-011)
- [ ] T003 [US1] AC2 an unknown customer is refused, in `demo-app/tests/test_page.py` (FR-011)
- [ ] T004 [US1] AC3 a customer's page ends the chat session before its script runs, in `demo-app/tests/test_page.py` (FR-011)
- [ ] T005 [US4] AC4 a missing setting is named and stops the start, in `demo-app/tests/test_settings.py` (FR-012, US4/AS3)
- [ ] T006 [US1] AC5 the secret is in no answer, log or error, in both files (FR-011)
- [ ] T007 The CI job "Demo app" in `.github/scripts/test_ci_workflow.py` (D-096)

## Phase 3: Implementation

- [ ] T008 Settings, the two customers and the pages in `demo-app/src/demo_app/main.py` and `page.html` (AC1 to AC5)
- [ ] T009 The job "Demo app" in `.github/workflows/ci.yml`, and its name in the `run` skill's table (D-096)
- [ ] T010 How to run it, in `demo-app/README.md`; the map in `.claude/knowledge-base.md`

## Phase 4: Checks

- [ ] T011 Two customers one after the other in one real browser, on the real Chatwoot (AC3, production verification)
- [ ] T012 Run the project's checks and record the results in the PR

## Coverage

| Criterion | Test task | Implementation task |
|---|---|---|
| AC1 | T002 | T008 |
| AC2 | T003 | T008 |
| AC3 | T004, and by hand T011 (the window is Chatwoot's and does not run in CI) | T008 |
| AC4 | T005 | T008 |
| AC5 | T006 | T008 |
