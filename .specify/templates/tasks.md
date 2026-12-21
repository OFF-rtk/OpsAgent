# Tasks: [FEATURE NAME]

**Input**: `spec.md`, `plan.md`, `research.md` (and `data-model.md`, `contracts/` if present)
**Tests**: mandatory and written first (core Article VII). Each test task names the acceptance
scenario it proves; each must fail for the spec's reason before its implementation task starts.

## Format: `- [ ] T### [P] [US#] Description in exact/file/path (FR-###, SC-###)`

- **[P]**: can run in parallel (different files, no dependency on an unfinished task)
- **[US#]**: the user story (story phases only)
- Every task names the exact file path and the requirement, success criterion or scenario it serves.
- Tasks are ticked `[X]` by the implement stage when done. Converge appends new phases; it never
  edits, renumbers or deletes an existing task.

<!-- Remove phases that have no tasks. Do not keep these sample lines. -->

## Phase 1: Setup

**Purpose**: only what the plan needs before any story (no speculative setup, Article VIII)

- [ ] T001 [Setup task] in [path] (plan: [decision])

---

## Phase 2: Foundational

**Purpose**: prerequisites that block every story

- [ ] T002 [Foundational task] in [path] (FR-###)

**Checkpoint**: foundation ready

---

## Phase 3: User Story 1 - [Title] (Priority: P1) MVP

**Goal**: [what this story delivers]
**Independent Test**: [how this story is shown to work alone]

### Tests for User Story 1 (write first, confirm they FAIL)

- [ ] T003 [P] [US1] Test for US1/AS1 "[scenario in short]" in [test path] (FR-001)
- [ ] T004 [P] [US1] Test for US1/AS2 "[...]" in [test path] (FR-002)

### Implementation for User Story 1

- [ ] T005 [US1] [Change] in [path] (FR-001)
- [ ] T006 [US1] [Change] in [path] (FR-002, SC-001)

**Checkpoint**: US1 tests pass; story works on its own

---

## Phase 4: User Story 2 - [Title] (Priority: P2)

**Goal**: [...]
**Independent Test**: [...]

### Tests for User Story 2 (write first, confirm they FAIL)

- [ ] T007 [P] [US2] Test for US2/AS1 "[...]" in [test path] (FR-003)

### Implementation for User Story 2

- [ ] T008 [US2] [Change] in [path] (FR-003)

**Checkpoint**: US1 and US2 both pass

---

## Phase N: Checks

- [ ] T0NN Run the project's checks and record the results in evidence.md (constitution: project checks)

---

## Dependencies & Execution Order

- Setup → Foundational → stories in priority order → Checks
- Within a story: tests (failing) → implementation → tests green → local commit
- [Story or task dependencies that break independence, if any, and why]

## Coverage

| Requirement / scenario | Test task | Implementation task |
|---|---|---|
| FR-001 / US1/AS1 | T003 | T005 |
