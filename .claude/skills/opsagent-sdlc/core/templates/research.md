# Trace Brief: [FEATURE NAME]

**Spec**: `spec.md` | **Traced at commit**: `[sha]` (the base commit unless stated) | **Date**: [DATE]
**Citation check**: [not run | passed on DATE | failed: N problems, fixed on DATE]

<!--
  How the code behaves TODAY in the areas the spec touches (core Article III). Rules:
  - Every behaviour claim cites the file path relative to the repository root, a colon, and a line
    or line range, and comes from reading the function body, not a name, a hook or a similar pattern.
  - Cite real paths only. The citation script checks every path:line in this file, comments included.
  - Every heading below is required. Write "none" when a section has nothing.
  - Keep bullets directly under each heading (no sub-headings), one claim per bullet.
  - Checked by: python -I .claude/skills/opsagent-sdlc/scripts/check_citations.py <research.md> --repo .
-->

## Scope traced

<!-- Which spec items (FR, SC, user stories) this brief covers, and what was deliberately not traced. -->

- [FR-001, US1: area traced]

## Entry points

<!-- Where the behaviour starts: request handlers, hooks, scheduled jobs, CLI commands, queries,
     UI events. One bullet each, with its citation and who or what triggers it. -->

- [Entry point and its trigger] (`<path>:<line>`)

## Behaviour today

<!-- One claim per bullet, each with at least one citation. Follow the path from each entry point
     down to the output. Note early returns, conditions, other callers of the same hook or function,
     and values derived elsewhere. -->

- [What the code does, stated precisely] (`<path>:<start>-<end>`)

## Completeness claims

<!-- Any "only", "every", "all", "never" claim, with the exact search that backs it in backticks
     and what it returned. A claim without a stated search is removed. -->

- [Claim, e.g. "X is set in exactly two places"]: `<exact search command or pattern>` returned [N matches: list]

## Not verifiable locally

<!-- Production or staging settings, real data, third-party configuration, scheduled jobs on the
     host, anything the local code cannot show. Say what would confirm each one. -->

- [What cannot be seen here, and who or what could confirm it]

## Open questions

<!-- Mark each one (blocking) if the plan cannot be written without the answer, and say who can
     answer it. Blocking questions stop the plan (core Article II). -->

- [Question] (blocking | non-blocking; who can answer)
