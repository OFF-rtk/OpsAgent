# Tasks: Try Chatwoot for real and record what works

**Input**: [issue 19](https://github.com/OFF-rtk/OpsAgent/issues/19), issue 2 in `specs/002-walking-skeleton/plan.md`; D-097, D-100.
**Trace**: none, because no existing product code changes. **Requirements served**: FR-014, SC-006, US5.

The issue's six criteria, in order: **AC1** the dated record, **AC2** the extra questions, **AC3** a real browser,
**AC4** replaced examples, **AC5** only from the laptop, **AC6** no key shown, `.env` not overwritten.

**Tests**: AC4 to AC6 have automated tests, which need no Chatwoot and run in CI. AC1 to AC3 are proven by the real run; a
test only checks that the record is complete and dated.

## Phase 1: Tests first

- [X] T001 [P] [AC5, AC6] `helpdesk/test_start.py`: what `.env` keeps and gets, nothing printed; Chatwoot's ports, versions and memory limits; the names in `.env.example`
- [X] T002 [P] [AC1, AC4, AC6] `trials/chatwoot/test_trial.py`: signature, replacing, no key gets out, the record, the saved examples
- [X] T003 Both folders in the "Working-method tests" job of `.github/workflows/ci.yml`

## Phase 2: Chatwoot on the laptop

- [X] T004 [AC5] `helpdesk/compose.yaml`
- [X] T005 [AC6] `helpdesk/start.py`, `helpdesk/seed.rb`, `.env.example`
- [X] T006 `helpdesk/README.md`

## Phase 3: The trial

- [X] T007 [AC1, AC2] `trials/chatwoot/trial.py`: the six abilities, forged identities, repeats, automatic messages, memory
- [X] T008 [AC3] The chat window in a real browser: `trials/chatwoot/browser.py`
- [X] T009 [AC4] `trials/chatwoot/examples/`, from a real run
- [X] T010 [AC1, AC2] `docs/integrations/chatwoot.md`, from the same run; corrections in `docs/architecture/sources.md` and `.claude/knowledge-base.md`

## Phase 4: Checks

- [ ] T011 From nothing: remove Chatwoot's data, start, run the trial, run the start again on a filled `.env`
- [ ] T012 The tests on the last commit; results in the PR

## Coverage

| Criterion | Checked by | Done by |
|---|---|---|
| AC1, AC2 | T002 (complete and dated), the real run | T007, T010 |
| AC3 | the real run, with a picture looked at | T008 |
| AC4 | T002 | T007, T009 |
| AC5 | T001, and the trial tries the laptop's other addresses | T004 |
| AC6 | T001, T002 | T005, T007 |
