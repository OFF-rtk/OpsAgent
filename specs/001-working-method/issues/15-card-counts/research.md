# Trace Brief: card counts in the board helper

**Issue**: 15 | **Traced at commit**: `1cba208` | **Date**: 2026-12-22

## Scope traced

- Both acceptance criteria of issue 15: what `show` prints. Not traced: `move`, which prints no list.

## Entry points

- `board.py show`, run by a person or an agent (`.claude/skills/opsagent-sdlc/scripts/board.py:109`)

## Behaviour today

- `show` collects the cards of every page (`.claude/skills/opsagent-sdlc/scripts/board.py:90-96`)
- It goes through the board's statuses in order, then "no status", and keeps the cards that hold an issue (`.claude/skills/opsagent-sdlc/scripts/board.py:97-98`)
- A status is printed, by name only, when it has at least one issue (`.claude/skills/opsagent-sdlc/scripts/board.py:99-100`)

## Completeness claims

- One test reads the output of `show`: `git grep -n "board.main(\[\"show\"\])"` returned 2 matches, and only the one in `test_show_groups_every_page_by_status` checks the text

## Not verifiable locally

none

## Open questions

none
