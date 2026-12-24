# Tasks: Replace Intercom with Chatwoot in the decisions and the plan

**Input**: [issue 31](https://github.com/OFF-rtk/OpsAgent/issues/31), a change to the approved plan of milestone 1.
**Trace**: none, because no product code changes. **Requirements served**: none new; FR-001, FR-002, FR-011 and FR-014 are
now met with Chatwoot.

**Tests**: documents have no failing test. The proof is a search for what is left of Intercom, a link check, a comparison of
the decision table with its sections, and the working-method tests.

## Phase 1: Evidence

- [X] T001 Try Chatwoot 4.21.0 on the laptop: the six abilities, forged identities, repeated notices, the bot key's limits, memory
- [X] T002 Read in Chatwoot's source what the trial cannot show: repeats, timeouts, what the signature covers

## Phase 2: The documents

- [X] T003 D-097 to D-100 in `.claude/decisions.md`, and the status of D-079, D-080, D-082, D-083 and D-095
- [X] T004 `spec.md`, `plan.md` and `specs/roadmap.md`
- [X] T005 `docs/architecture/walking-skeleton.md`, its three pictures, and `sources.md`
- [X] T006 `.claude/sdlc.md` and `.claude/knowledge-base.md`
- [X] T007 The developer's comment on issue 23 in the plan

## Phase 3: Checks and GitHub

- [X] T008 Search for Intercom, links, decision table, working-method tests; results in the PR
- [X] T009 The texts of issues 19 and 21 to 25, taken from the plan
