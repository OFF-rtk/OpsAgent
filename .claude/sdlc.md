# Way of working: GitHub-driven SDLC, solo developer with agents

Adapted from the developer's sdlc-core kit (modelled on GitHub Spec Kit), without its multi-person
parts. GitHub is the source of truth for state. The developer reviews and merges every PR.

## The flow
```
Milestone ──► spec ──► clarify ──► checklist ──► plan (+ decisions, diagram) ──► issues
                                                                                   │
                     ┌─────────────────────────────────────────────────────────────┘
                     ▼
   per issue: branch ──► tests first ──► implement ──► converge ──► PR ──► developer review ──► merge
```

### 1. Milestone
- A GitHub milestone with a one-paragraph goal and a definition of done that can be demonstrated.
- Milestones are small enough to finish in about a week. The first is a walking skeleton that runs end to end.
- Agents propose milestones; the developer approves them before they are created.

### 2. Spec (per milestone): `specs/<NNN-name>/spec.md`
- From `.specify/templates/spec.md`. **What and why only**: no technologies, files or code structure.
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
  - one reviewable change (aim: reviewable in under 30 minutes);
  - links the spec requirements it serves (`FR-###`, `SC-###`);
  - acceptance criteria a test can check;
  - labels: `type:feature|fix|chore|docs|eval`, `area:<component>`, `status:*` (below).
- Agents may create issues once the developer has approved the plan.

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
- One PR per issue, using `.github/pull_request_template.md`. The description teaches: what changed,
  **why this way, what was rejected, what fails without it**, how each acceptance criterion is tested,
  eval results if relevant, known limits, and **questions the developer should be able to answer** about
  this change (for interview practice).
- CI must pass. The agent fixes CI failures on its own branch.
- **The developer reviews and merges.** Agents never merge.

### 10. Review fixes
- Each review comment: confirm it, fix it with a test where it applies, push to the same branch, reply
  saying what changed. Don't argue with or silently skip a comment; if you disagree, explain and let the developer decide.

## Status labels (state lives on GitHub)
| Label | Meaning |
|---|---|
| `status:spec` | Milestone being specified |
| `status:ready` | Issue approved, can be started |
| `status:in-progress` | Agent working on it |
| `status:blocked` | Waiting on a developer answer (the question is in a comment) |
| `status:in-review` | PR open, waiting for the developer |
| `status:changes-requested` | Review comments to address |

Closed issue = merged PR. There is no other state store.

## Sync
When the developer says "sync" (or starts a session), read the open milestone, its issues, open PRs,
review comments and CI status from GitHub, and report what is waiting on the developer and what the
agent will do next. Then do it.

## GitHub permissions for agents (D-008)
- **Allowed**: push feature branches; open and update PRs; create and edit issues, labels and milestones
  (milestones only after the developer approves them); comment.
- **Never**: merge; push to `main`; force-push; delete branches others may use; change branch protection,
  secrets, settings, collaborators or visibility.
- **Server-side enforcement**: once the repository exists, `main` is protected (PR required, CI required,
  the developer's approval required). The developer sets this up; the agent gives the steps.

## Gates
| Gate | When | Who |
|---|---|---|
| Milestone approved | Before its spec | Developer |
| Spec clarified | Before the plan | Developer answers blocking questions |
| Design approved (diagram + decisions) | Before issues | Developer |
| Tests fail first | Before implementation | Agent, shown in the PR |
| CI green, evals not regressed | Before review | CI |
| Review + merge | Every PR | Developer |
