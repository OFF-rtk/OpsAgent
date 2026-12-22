# Tasks: card counts in the board helper

**Input**: issue 15 and this issue's `research.md`. No spec: milestone 0 has none, so criteria are named AC1 and AC2.

## Tests (write first, confirm they FAIL)

- [X] T001 Test for AC1 "a status heading ends with its number of issues" in .claude/skills/opsagent-sdlc/tests/test_board.py
- [X] T002 Test for AC2 "a status with no issues is not printed" in the same file. It passes today: it guards against a `QA (0)`

## Implementation

- [X] T003 Print the number after the status in .claude/skills/opsagent-sdlc/scripts/board.py (AC1)

## Checks

- [X] T004 Run the plugin's tests; run `show` against the real board
