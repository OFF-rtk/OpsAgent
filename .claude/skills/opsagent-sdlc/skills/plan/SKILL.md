---
name: plan
description: Turns a milestone's spec into a design the developer can approve - the plan, its decisions with what was rejected, a diagram, and the full text of every issue - and, after the approval, has the milestone and its issues created on GitHub. Use when a milestone's spec is ready, or the developer asks for a plan, a design or the issues of a milestone.
---

# plan: the design, up to the developer's approval

Rules: `core/constitution.md` and `.claude/sdlc.md` (steps 5 and 6). Read both first; where this file differs, they win.

## Inputs
- `specs/<NNN-name>/spec.md` with no open question that blocks the design.
- `.claude/decisions.md` and `docs/architecture/system-design.md`: what is already decided is used, not decided again.

## Outputs
- `specs/<NNN-name>/plan.md`, and `research.md` beside it when the design rests on existing code.
- New entries in `.claude/decisions.md`; a diagram in `docs/architecture/`.
- After the approval: the GitHub milestone, and in it one issue per part, in Todo.

## Board moves
No card → Todo, for each new issue. GitHub does not do this by itself here (D-087, note), so whoever creates the issue
adds its card and sets the status.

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
8. **After the yes**, write the approval at the top of the plan, as `**Status**: approved by the developer, <date>`. Set its
   decisions to **Accepted**. Commit all of it locally as the bot (`run` shows how).
9. **Create the milestone, then its issues**, through the housekeeping session (`sdlc.md`, Sessions). Send it the local
   branch, the milestone's folder and the approved texts. It checks the approval in the committed plan:
   ```bash
   git show <branch>:specs/<NNN-name>/plan.md
   ```
   No such status line: it stops and creates nothing. With it, it goes ahead and does not ask the developer again: the plan's
   approval is the green light (D-088), and D-008 allows the rest. First the milestone:
   ```bash
   GH_TOKEN=$(gh auth token --user OFF-rtk-bot) gh api repos/OFF-rtk/OpsAgent/milestones -f title="<name>" -f description="<goal and done when>"
   ```
   Then each issue, with its text in a file (a missing label is created first):
   ```bash
   GH_TOKEN=$(gh auth token --user OFF-rtk-bot) gh label create "<label>" --repo OFF-rtk/OpsAgent --description "<meaning>"
   GH_TOKEN=$(gh auth token --user OFF-rtk-bot) gh issue create --repo OFF-rtk/OpsAgent --title "<title>" --milestone "<name>" --label "<labels>" --body-file <file>
   GH_TOKEN=$(gh auth token --user OFF-rtk-bot) gh project item-add 1 --owner OFF-rtk --url <issue link>
   python .claude/skills/opsagent-sdlc/scripts/board.py move <N> "Todo"
   ```
   At the end, `board.py show` must list every new issue under Todo. Then write the real issue numbers into the plan.
10. **Hand over to `sync`**, which starts the first issue.
