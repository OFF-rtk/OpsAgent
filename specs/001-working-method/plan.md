# Milestone 0: the working method

**Status**: approved by the developer, 2026-12-22. That approval is the green light for its issues (D-088).

## Goal
The way of working runs on GitHub by itself: the decisions are recorded on `main`, the board moves when the developer
acts, and every agent session follows the same skills and guard. Milestone 1 (the walking skeleton) is then built
the way every later milestone will be.

## Done when (each one shown, not described)
1. `main` holds D-001 to D-088, `sdlc.md`, `CLAUDE.md`, the knowledge base and this plan.
2. On a test issue, the developer's three actions move the card: an answer on a `needs-input` issue → In progress;
   "changes requested" on a PR → In progress; merging a PR → Production verification.
3. A new session opened at the repository root loads opsagent-sdlc, and its guard blocks a test merge command and a
   push to `main`.
4. The plugin's skills take one small issue from Todo to QA on their own.

No product spec: this milestone changes how work is done, not what OpsAgent does. Its requirements are the decisions
D-084 to D-088 and `sdlc.md`.

## Issues

| # | Issue | Depends on | Size |
|---|---|---|---|
| 1 | Record the working method on `main` | - | docs only |
| 2 | Board automation: move cards on the developer's actions | 1 | small |
| 3 | opsagent-sdlc, part 1: plugin, rules, guard, board helper | 1 | medium |
| 4 | opsagent-sdlc, part 2: the skills | 3 | medium |

2 and 3 can run at the same time (at most 2 sessions, D-088).

### 1. Record the working method on `main`
- **What**: one PR with the files already written in the planning session: `.claude/decisions.md` (D-084 to D-088),
  `.claude/sdlc.md`, `.claude/CLAUDE.md`, `.claude/knowledge-base.md`, the PR template (`Part of #N` instead of
  `Closes #N`) and this plan. The stack (D-075 to D-083) and the updated spec are already on `main`, from the first
  commit.
- **Acceptance**: every relative link in those files resolves; every decision in the table has a matching section
  with the same status; the PR description lists D-084 to D-088 with one line on why for each.
- **Production verification**: the files read correctly on GitHub.

### 2. Board automation: move cards on the developer's actions
- **What**: a GitHub Actions workflow using the `PROJECT_TOKEN` secret, with the logic in a small tested script:
  - a comment by OFF-rtk on an issue labelled `needs-input` → remove the label, Status In progress, assign the bot;
  - a review with "changes requested" → the PR's issue to In progress;
  - a merged PR → its issue to Production verification, assigned to OFF-rtk.
- **Key point**: PRs must **not** use `Closes #N`. GitHub would close the issue on merge, and the built-in "item
  closed → Done" would skip Production verification. A PR names its issue by its branch (`<N>-<slug>`) and a
  `Part of #N` line; the developer closes the issue after verifying.
- **Acceptance**: unit tests for the event → status logic; the workflow file passes a workflow linter; a dry run on
  a test issue shows each move.
- **Production verification**: the developer does the three actions on a test issue and sees the card move.

### 3. opsagent-sdlc, part 1: plugin, rules, guard, board helper
- **What**: `.claude/skills/opsagent-sdlc/` with its manifest; `core/constitution.md` (sdlc-core's articles adapted,
  plus OpsAgent's own: no forbidden action, evaluations for any change to the agent's behaviour, privacy); the
  templates moved from `.specify/templates/` (Spec Kit licence kept); the citation-check script from sdlc-core; a
  **guard hook** that blocks `gh pr merge`, pushes to `main`, force-pushes, history rewrites, repository setting,
  protection, secret and collaborator changes, and GitHub writes not made as OFF-rtk-bot (except the housekeeping
  session's board and issue work as OFF-rtk); a **board helper** script (move an issue's card, read the board).
- **Acceptance**: tests for the guard (each blocked command blocked, ordinary commands allowed) and the board
  helper; the plugin passes `claude plugin validate`.
- **Production verification**: a new session at the repository root shows the plugin loaded, and its guard blocks a
  test `gh pr merge`.

### 4. opsagent-sdlc, part 2: the skills
- **What**: `milestone`, `plan`, `sync`, `start`, `run`, `ask`, `fix`, `verify` (D-088), each written from the
  matching sdlc-core skill where one exists, using the board helper and the bot identity (`sdlc.md` → Identities).
- **Acceptance**: each skill names its inputs, outputs, board moves and hard stops; a dry run of `start` and `run` on
  a throwaway issue reaches QA with a draft PR that is then closed.
- **Production verification**: the first issue of milestone 1 is taken from Todo to QA by these skills.

## How these PRs reach `main`
The planning session has no GitHub writes. Issue 1's files are committed locally on its branch here, then an issue
session pushes the branch as OFF-rtk-bot and opens the PR. Issues 2 to 4 are built entirely in their own sessions.
