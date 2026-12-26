# Way of working: GitHub-driven SDLC, solo developer with agents

Takes ideas from the developer's sdlc-core kit (modelled on GitHub Spec Kit) but does not use it: sdlc-core belongs
to a different project, and its skills, rules and guard do not apply here. GitHub is the source of truth for state.
Agents do the development, testing and GitHub housekeeping; the developer answers questions, reviews, QAs, merges and
checks production (D-084 to D-087).

## The flow
```
Milestone ──► spec ──► clarify ──► checklist ──► plan (+ decisions, diagram) ──► issues
                                                                                   │
                     ┌─────────────────────────────────────────────────────────────┘
                     ▼
   per issue: branch ──► tests first ──► implement ──► converge ──► draft PR ──► Playwright/CI ──► developer QA
              ──► approve + merge ──► production verification ──► close
```

### 1. Milestone
- A GitHub milestone with a one-paragraph goal and a definition of done that can be demonstrated.
- Milestones are small enough to finish in about a week. The first is a walking skeleton that runs end to end.
- Agents propose milestones; the developer approves one before its spec is written. It is created on GitHub together
  with its issues, after the plan's approval (step 6).

### 2. Spec (per milestone): `specs/<NNN-name>/spec.md`
- From `.claude/skills/opsagent-sdlc/core/templates/spec.md`. **What and why only**: no technologies, files or
  code structure.
- Prioritised user stories with Given/When/Then scenarios (including "must not" outcomes),
  requirements `FR-###`, measurable success criteria `SC-###`, edge cases, assumptions, out of scope.
- At most 3 `[NEEDS CLARIFICATION]` markers. Everything else becomes a labelled assumption.
- Self-check written to `specs/<NNN>/checklists/requirements.md`.

### 3. Clarify
- Settle each open question from evidence first (code, decisions, knowledge base). Record each answer
  with its source: `agent-resolved` (with citations), `agent assumption` (with why), or `answered by developer`.
- Ask the developer only what evidence can't settle and what blocks the plan, **all questions at once**,
  each with a recommended answer.

### 4. Checklist
- At most 12 items checking the spec's quality where a gap would get the wrong thing built.
  The agent judges each against the spec, cites the section, and fixes the spec where it fails.

### 5. Plan (per milestone): `specs/<NNN>/plan.md`
- The design: components, data flow, contracts, and a diagram in `docs/architecture/` (Mermaid source
  plus a rendered view) for the developer's approval.
- Every significant choice becomes an entry in `.claude/decisions.md` with what was rejected and why.
- Claims about existing code are cited as `path:line`. Sources for patterns go in `docs/architecture/sources.md`,
  each marked checked, known-not-re-checked, or our design.

### 6. Issues
- The plan is split into GitHub issues under the milestone. Each issue:
  - one reviewable change. With product code, a person can review its PR in one sitting, about 30 minutes, or it is
    split; setup and docs may stay whole (D-089);
  - links the spec requirements it serves (`FR-###`, `SC-###`);
  - acceptance criteria a test can check;
  - labels: `type:feature|fix|chore|docs|eval`, `area:<component>`; `needs-input` while waiting for the developer.
    Where an issue stands is the board's Status (below), not a label.
- Once the developer has approved the plan, agents create the milestone and its issues. The approval is the plan's
  Status line; nobody asks for it a second time.
- Each issue gets a code trace (how the code behaves today, cited `path:line`), tasks and tests; the spec and
  plan stay at milestone level (D-088). The trace and tasks live in `specs/<NNN>/issues/<issue>-<slug>/`.

### 7. Implement (per issue)
- Branch: `<issue-number>-<short-slug>` from up-to-date `main`.
- **Tests first**: write the tests for the acceptance criteria, run them, confirm they fail for the
  right reason, commit them. Then implement until they pass. Never weaken an approved test to make it
  pass; if a test looks wrong, stop and ask.
- Evaluation-affecting changes (prompts, models, policies, tools) must run the eval suite and report
  the before/after numbers in the PR.
- Small, meaningful commits. Commit messages end with the attribution lines the environment provides.

### 8. Converge
- Before opening the PR, compare the diff with the issue, spec and plan. Fix gaps or list them in the PR
  as known limits. Nothing unrequested slips in.

### 9. Pull request
- One PR per issue, using `.github/pull_request_template.md`. It says `Part of #N`, never `Closes #N`: GitHub would
  close the issue on merge and the card would skip Production verification. The description teaches: what changed,
  **why this way, what was rejected, what fails without it**, how each acceptance criterion is tested,
  the checks run and not run, eval results if relevant, the agent's assumptions, known limits, how to QA it and what to
  check after the merge, and **questions the developer should be able to answer** about this change (for interview
  practice).
- The PR is opened as a draft while the agent tests (board: Testing). Playwright covers the screen; CI must pass.
  The agent fixes failures on its own branch.
- When everything is green, the agent marks it ready, requests the developer's review and moves the card to QA.
- **The developer QAs it locally, approves and merges.** Agents never merge. `main` accepts nothing else: 1
  approval required, stale approvals dismissed, conversations resolved, no bypass (D-084).

### 10. Review fixes
- Each review comment: confirm it, fix it with a test where it applies, push to the same branch, reply
  saying what changed. Don't argue with or silently skip a comment; if you disagree, explain and let the developer decide.

## The board (state lives on GitHub, D-086, D-087)
GitHub Project "OpsAgent" (owned by OFF-rtk), every issue on it, Status field:

| Status | Meaning | Moved there by | Assigned to |
|---|---|---|---|
| Todo | Issue written, in a milestone | the agent that creates the issue | nobody |
| In progress | An agent session is working on it | the agent | OFF-rtk-bot |
| Needs input | The agent asked a question in an issue comment and added `needs-input` | the agent | OFF-rtk |
| Testing | Code done; draft PR; the agent runs the tests, Playwright included | the agent | OFF-rtk-bot |
| QA | PR ready, checks green, the developer's review requested | the agent | OFF-rtk |
| Production verification | PR merged; the developer checks it where it runs | Actions, on merge | OFF-rtk |
| Done | The developer confirmed it and closed the issue | built-in, on close | - |

- Back moves: the developer's answer on a `needs-input` issue → In progress (Actions removes the label); "changes
  requested" on the PR → In progress.
- Agents move their own steps as the machine account, with the board helper (it calls `gh project item-edit`):
  `python .claude/skills/opsagent-sdlc/scripts/board.py move <issue> "<status>"`; `show` lists the board.
- **Production verification**, until the hosted demo exists: the production-like local run (the same container images
  built from `main`, production settings, its own database, Intercom through a tunnel). Afterwards: the hosted demo,
  deployed from `main` after each merge.
- A question to the developer always goes on the issue as a comment, all questions at once, each with a recommended
  answer. Not on the PR: only an answer on the issue moves the card back.

## Sessions
- **The tooling is the opsagent-sdlc plugin** in `.claude/skills/opsagent-sdlc/` (D-088). It holds the constitution
  (`core/constitution.md`: the rules no change may break), the templates, the guard hook, the board helper, the
  citation check and eight skills, called as `/opsagent-sdlc:<skill>`:

  | Skill | What it does | Steps above |
  |---|---|---|
  | `milestone` | Proposes a milestone; writes and checks its spec | 1 to 4 |
  | `plan` | Design, decisions, diagram and issue texts, up to the developer's approval | 5, 6 |
  | `sync` | Reports what waits on whom; starts and briefs issue sessions | Sync, below |
  | `start` | An issue's new session takes the issue: Todo → In progress | 7 |
  | `run` | Trace, tasks, tests, code, draft PR, checks: In progress → QA | 6 to 9 |
  | `ask` | Every blocking question in one issue comment, and picking up after the answer | The board |
  | `fix` | Review comments one by one, back to QA | 10 |
  | `verify` | The developer's check after the merge | Production verification |

  The skills say how; this file says what and wins when they differ. A session loads the plugin from the main folder
  when it starts, so a change to it works after the merge, a pull there and a new session.
- **Green light**: the developer's approval of a milestone's plan. Agents then pick up that milestone's Todo issues
  on their own, at most **2 issue sessions at once** (D-088).
- **One new session per issue, one PR each.** It starts fresh, reads these files, works in its own worktree and
  branch, and ends when its PR is in QA (it resumes for review fixes).
- **One housekeeping session** carries out GitHub writes the planning session sends it: issues, labels, milestones,
  board changes. It edits no files.
- The planning session (milestones, specs, plans, decisions) does no GitHub writes itself.

## Identities (D-085)
- **Agents work as the machine account `OFF-rtk-bot`**, never as OFF-rtk, so the developer can approve their PRs.
  - `gh`: the developer's active account stays OFF-rtk. Agents run each `gh` write with the bot's login:
    `GH_TOKEN=$(gh auth token --user OFF-rtk-bot) gh ...` (Git Bash). The token is never printed or stored.
  - Commits: `git -c user.name="OFF-rtk-bot" -c user.email="371787375+OFF-rtk-bot@users.noreply.github.com" commit`
    (GitHub's private address). Not `git config user.name ...`: worktrees share one config file, so that would also
    change the developer's identity in the main folder. The guard hook blocks it.
  - Push through the bot's SSH host: `git push git@github-offrtk-bot:OFF-rtk/OpsAgent.git <branch>`.
- **No exceptions**: every agent session writes to GitHub as the bot, the housekeeping session included (developer,
  2026-12-22, D-085). The guard hook blocks a write made any other way, and blocks the bot's commands while the bot is
  signed out of `gh`: `gh` would ignore the empty token and write as the developer.
- **The developer, as OFF-rtk**: answers questions, reviews, approves, merges, checks production, closes issues.
- Never the work account (2HMG-CC-Dev).

## Sync
When the developer says "sync" (or starts a session), read the board, the open milestone, its issues, open PRs,
review comments and CI status from GitHub (the `sync` skill), and report what is waiting on the developer (Needs input,
QA, Production verification) and what the agents will do next. Then do it.

## GitHub permissions for agents (D-008)
- **Allowed**: push feature branches; open and update PRs; create and edit issues, labels and milestones
  (milestones only after the developer approves their plan); comment; assign; move board cards.
- **Never**: merge; push to `main`; force-push; delete branches others may use; change branch protection,
  secrets, settings, collaborators or visibility.
- **Server-side enforcement** (set up by the developer 2026-12-21, D-084): `main` takes changes only through PRs with
  the developer's approval, admins included. The checks of
  `.github/workflows/ci.yml` (D-096) become required once the developer adds them there.

## Gates
| Gate | When | Who |
|---|---|---|
| Milestone approved | Before its spec | Developer |
| Spec clarified | Before the plan | Developer answers blocking questions |
| Design approved (diagram + decisions) | Before issues | Developer |
| Tests fail first | Before implementation | Agent, shown in the PR |
| CI and Playwright green, evals not regressed | Before QA | Agent and CI |
| QA locally, approve, merge | Every PR | Developer |
| Production verification, close the issue | After every merge | Developer |
