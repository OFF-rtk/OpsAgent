# Tasks: issue 21, receive a customer's message and show its story

**Input**: issue 21 and both comments on it, `spec.md`, `plan.md` (issue 4 there), `research.md` here.
AC1 to AC8 are the issue's acceptance criteria in order; C1 and C2 are the two comments.

## Tests first (all in `backend/tests/` unless said otherwise; see each fail)

- [X] T001 AC1 a signed customer notice: one notice, one job, a step; a failed save is not confirmed, `test_receive.py` (FR-001)
- [X] T002 AC2 AC6 no, wrong, changed or old signature: 401, every table empty, `test_receive.py` (FR-002, SC-004)
- [X] T003 AC3 the same notice twice, also at the same moment, `test_receive.py` (FR-003, SC-003)
- [X] T004 AC4 other events, automatic, own, private and unreadable notices: 200, nothing saved, `test_receive.py`
- [X] T005 AC5 C1 database off, silent from the start, frozen later, or slow: 500 and `/health` 503 in under 5 s,
  `test_receive_database.py`
- [X] T006 AC7 the customer's text is in no table and no log line, `test_receive.py` (FR-010)
- [X] T007 AC8 the story command, `test_story.py` (FR-009)
- [X] T008 the adapter on the recorded notices; the signing secret is a needed, hidden setting,
  `test_chatwoot_notices.py`, `test_settings.py` (FR-002, FR-012)
- [X] T009 the database keeps the rules of the tables; the scripts run forwards and back, `test_tables.py`,
  `test_migrations.py`
- [X] T010 C2 step 8 of the `run` skill tests the folders CI tests, `.github/scripts/test_ci_workflow.py`

## Implementation

- [X] T011 tables and script 0002 in `backend/src/opsagent/records/` and `backend/migrations/` (T009)
- [X] T012 the whole-wait limit in `records/database.py` (T005)
- [X] T013 `adapters/helpdesk/`: `verify` and `parse` (T002, T004, T008)
- [X] T014 `tickets/receive.py`, the address in `api.py`, the setting, the module borders (T001, T003, T006)
- [X] T015 `story.py` (T007)
- [X] T016 the `run` skill's command (T010); knowledge base and helpdesk README where this makes them wrong

## Checks

- [X] T017 the checks of the `run` skill, CI, and the real Chatwoot; results in the PR
