# Tasks: Try Intercom for real and record what works

**Input**: [issue 19](https://github.com/OFF-rtk/OpsAgent/issues/19), issue 2 of `../../plan.md`; FR-014 and SC-006 of `../../spec.md`.
**Trace**: none, because no existing code changes.

The issue's criteria, in order: **AC1** the six results in the record, **AC2** the four extra answers, **AC3** saved examples
with everything personal replaced, **AC4** no key printed, saved or committed.

**Tests**: the script is tested against a small fake Intercom, so that the developer has to be asked only once. The fake
proves the script, never Intercom: AC1 and AC2 are proven only by the real run (US5 in the plan's test table).

## Answers

- May this run use ngrok if Cloudflare's tunnel still does not work
  ([question 2](https://github.com/OFF-rtk/OpsAgent/issues/19#issuecomment-8004257859))? **Yes, if needed** (answered by
  developer in the session's chat, 2026-12-24). For this run only: D-095 stays as it is.

## Phase 1: Tests first

- [X] T001 [AC1, AC2] The whole trial against the fake: all six abilities, a repeated notice, a signed-in customer, in `trials/intercom/test_trial.py`
- [X] T002 [AC1] A forged or changed notice is refused; an ability that is refused is recorded as "did not work"
- [X] T003 [AC3] Replacing: nothing from the original stays, equal numbers stay equal, the shape is kept
- [X] T004 [AC4] No key in the output, the saved files or an error; a missing setting is named without any value
- [X] T005 [AC1, AC3] The record has a dated line for each ability, and the saved examples are replaced ones (red until T010)

## Phase 2: The script

- [X] T006 [AC1 to AC4] `trials/intercom/trial.py` and its `README.md`
- [X] T007 `.env.example` with every name the milestone needs; `last-run/` in `.gitignore`
- [ ] T008 [AC1] The tunnel tried for real, without any key: `HEAD` and a signed notice from outside.
  2026-12-23: it starts and connects, but its address never exists in DNS (error 1016), with two releases and both transports.
  A container does reach the script. The script now checks its address before it asks anyone, and takes another tunnel's
  address (`--address`)

## Phase 3: The real run

- [ ] T009 Ask the developer once, on the issue: workspace, two apps, permissions, `.env`, and the run
- [ ] T010 [AC1, AC2, AC3] `docs/integrations/intercom.md` and `trials/intercom/examples/` from the real run; correct `docs/architecture/sources.md`
- [ ] T011 Search the whole branch for keys; run all tests on the last commit; record the results in the PR

## Coverage

| Criterion | Test task | Implementation task |
|---|---|---|
| AC1 / FR-014, SC-006, US5/AS1 | T001, T002, T005 | T006, T010 |
| AC2 | T001 | T006, T010 |
| AC3 | T003, T005 | T006, T010 |
| AC4 | T004, T011 | T006, T007 |
