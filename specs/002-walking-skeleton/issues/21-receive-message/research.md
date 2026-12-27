# Trace Brief: issue 21, receive a customer's message and show its story

**Spec**: `specs/002-walking-skeleton/spec.md` | **Traced at commit**: `c724a4e` | **Date**: 2026-12-27
**Citation check**: passed on 2026-12-27

## Scope traced

- FR-001, FR-002, FR-003, FR-009, FR-010, SC-003, SC-004, and both comments on issue 21. Only the code this issue
  changes: the API, the database connection, the settings, the database scripts, the module borders and step 8 of the
  `run` skill. Chatwoot itself is not traced here: `docs/integrations/chatwoot.md` records what it really does.

## Entry points

- The API is built by `create_app`, started by Uvicorn (`backend/src/opsagent/api.py:9-21`).
- Its only address is `GET /health` (`backend/src/opsagent/api.py:14-19`).
- The database scripts run from `migrations/env.py`, with the database address only (`backend/migrations/env.py:13-16`).

## Behaviour today

- The API loads its settings and makes the engine at start; nothing is connected yet (`backend/src/opsagent/api.py:11`).
- The only setting read is `DATABASE_URL` (`backend/src/opsagent/settings.py:20-36`).
- The connection has one limit, 3 seconds to connect (`backend/src/opsagent/records/database.py:16`).
- A kept connection is tried with a question of its own before use, and that wait has no limit
  (`backend/src/opsagent/records/database.py:14-16`).
- `is_reachable` waits for `SELECT 1` with no limit, so `/health` waits without an end when a connected database stops
  answering (`backend/src/opsagent/records/database.py:19-26`).
- There are no tables: the only script does nothing (`backend/migrations/versions/0001_start.py:3-12`).
- The module borders know two layers, `api` above `records` and `settings` (`backend/pyproject.toml:42-45`).
- Step 8 of the `run` skill tests two folders, while CI tests four
  (`.claude/skills/opsagent-sdlc/skills/run/SKILL.md:71`, `.github/workflows/ci.yml:80-82`).

## Completeness claims

- `DATABASE_URL` is the only setting the backend reads: `grep -rn "environment.get\|os.environ\|getenv" backend/src`
  returned the lines of `settings.py` only.

## Not verifiable locally

- How the rented server's database behaves under load (D-098): a later milestone.

## Open questions

- none
