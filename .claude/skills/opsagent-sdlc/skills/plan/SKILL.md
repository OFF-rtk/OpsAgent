---
name: plan
description: Turns a milestone's spec into a design the developer can approve - the plan, its decisions with what was rejected, a diagram, and the full text of every issue - and, after the approval, has the issues created on the board. Use when a milestone's spec is ready, or the developer asks for a plan, a design or the issues of a milestone.
---

# plan: the design, up to the developer's approval

Rules: `core/constitution.md` and `.claude/sdlc.md` (steps 5 and 6). Read both first; where this file differs, they win.

## Inputs
- `specs/<NNN-name>/spec.md` with no open question that blocks the design.
- `.claude/decisions.md` and `docs/architecture/system-design.md`: what is already decided is used, not decided again.

## Outputs
- `specs/<NNN-name>/plan.md`, and `research.md` beside it when the design rests on existing code.
- New entries in `.claude/decisions.md`; a diagram in `docs/architecture/`.
- After the approval: one GitHub issue per part, in the milestone, in Todo.

## Board moves
New issues land in Todo. The built-in rule adds the card; whoever creates the issue checks its status.

## Hard stops
- **The developer's approval.** It is the green light for every issue of the milestone (D-088), so nothing is created or
  started before it.
- **A paid service, a new account, or a reversed decision**: a separate question, even inside an approved plan.

## Steps
1. **Trace** the code the design builds on, as in `run` step 1. No code yet: say so in the plan.
2. **Design** from `core/templates/plan.md`: components, how data flows, what each part promises the others, how each
   scenario is tested. The smallest design that meets the spec. Fill in the constitution check before and after.
3. **Decisions.** Each significant choice gets the next free number: what was chosen, why, and what was rejected and why.
   Status **Proposed**. For anything that may have changed (a price, a limit, a library's behaviour), read the current
   source and note the date.
4. **Diagram**: Mermaid source and a rendered picture in `docs/architecture/`. Sources of patterns go in `sources.md` there.
5. **Issues**, in the plan's Issues section: a table (issue, depends on, size), then each issue's full text:
   - what and why, and the `FR-###` / `SC-###` it serves;
   - acceptance criteria a test can check, one "must not" among them;
   - **Production verification**: what the developer will check after the merge;
   - labels `type:...` and `area:...`.

   Product code: a person can review the PR in about 30 minutes, or the issue is split (D-089). Setup and docs may stay
   whole. **The first issue puts the spec, plan, decisions and diagram on `main`**, and names the local branch they wait
   on; all others depend on it, because their sessions start from `main`.
6. **Check yourself**: every requirement and criterion has an issue; no issue lacks one; no two issues that can run
   together change the same files; the plan contradicts no Accepted decision. Fix what fails.
7. **Present it** for a developer who is learning: what will be built in plain words, the diagram, each decision with your
   recommendation and what was rejected, the issues in order, and your assumptions. No list of questions: one, at the end.
   Do they approve the plan?
8. **After the yes**: plan status "approved by the developer, <date>", its decisions **Accepted**, all committed locally as
   the bot (`run` shows how).
9. **Create the issues** through the housekeeping session, which asks the developer for its own yes. Per issue, with the
   text in a file (a missing label is created first):
   ```bash
   GH_TOKEN=$(gh auth token --user OFF-rtk-bot) gh label create "<label>" --repo OFF-rtk/OpsAgent --description "<meaning>"
   GH_TOKEN=$(gh auth token --user OFF-rtk-bot) gh issue create --repo OFF-rtk/OpsAgent --title "<title>" --milestone "<name>" --label "<labels>" --body-file <file>
   python .claude/skills/opsagent-sdlc/scripts/board.py show
   ```
   Every new issue must be under Todo. If one has no status, move it; if it has no card, add it first:
   ```bash
   GH_TOKEN=$(gh auth token --user OFF-rtk-bot) gh project item-add 1 --owner OFF-rtk --url <issue link>
   python .claude/skills/opsagent-sdlc/scripts/board.py move <N> "Todo"
   ```
   Then write the real issue numbers into the plan.
10. **Hand over to `sync`**, which starts the first issue.
