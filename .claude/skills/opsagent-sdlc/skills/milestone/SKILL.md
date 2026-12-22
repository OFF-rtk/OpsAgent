---
name: milestone
description: Proposes the next milestone and, once the developer approves it, writes its spec (what and why, no technology), settles open questions from evidence, and checks the spec against a short checklist. Use when the developer asks what comes next, wants a new milestone, or wants a spec written for one.
---

# milestone: propose it, then write its spec

Rules: `core/constitution.md` (Articles I and II) and `.claude/sdlc.md` (steps 1 to 4). Read both first; where this file
differs, they win.

## Inputs
- `.claude/knowledge-base.md`, `.claude/decisions.md`, `specs/000-system/spec.md`, `docs/architecture/system-design.md`.
- What earlier milestones left open: Known limits in their PRs, and open issues.

## Outputs
- A milestone the developer approved: a name, a goal in one paragraph, a "done when" that can be shown.
- `specs/<NNN-name>/spec.md` (next free number) and `specs/<NNN-name>/checklists/requirements.md`, committed locally.

## Board moves
None. A milestone has no card; its issues get theirs in `plan`.

## Hard stops
- **The developer's approval of the milestone**, before its spec is written or anything is created on GitHub.
- **A blocking question that no evidence settles.** No issue exists yet, so ask in the chat: all questions at once, each
  with a recommended answer.
- **Something that contradicts an Accepted decision**: show both sides. Only the developer reverses a decision.

## Steps
1. **Read the inputs.** Then find the smallest next step that shows something working from one end to the other.
2. **Propose one milestone**, in plain words, for a developer who is learning:
   - name, goal, and "done when": each point something they can watch happen;
   - which parts of the system spec it covers, and what it leaves for later;
   - why this one next, and what was rejected and why;
   - its size: about a week. Bigger means split it.

   End with one question: approve it? Change it until they say yes.
3. **Create it on GitHub.** The planning session writes nothing there; the housekeeping session does (`sdlc.md`, Sessions).
   Send it the exact text. It asks the developer for the yes itself, because a yes passed on does not count.
   ```bash
   GH_TOKEN=$(gh auth token --user OFF-rtk-bot) gh api repos/OFF-rtk/OpsAgent/milestones -f title="<name>" -f description="<goal and done when>"
   ```
   The spec does not wait for this.
4. **Write the spec** from `core/templates/spec.md`. What and why only. Include the "must not" outcomes: what a customer
   must never be able to make the agent do belongs in every spec that touches tickets or actions.
5. **Settle the questions** (`sdlc.md`, step 3). Look at evidence first. Write each answer under Clarifications with its
   source: `agent-resolved` with a citation, `agent assumption` with a reason, or `answered by developer`. Ask only what
   blocks the plan.
6. **Check the spec** in `checklists/requirements.md`, from `core/templates/checklist.md`: at most 12 questions, only where a
   gap would get the wrong thing built. Judge each one yourself, cite the spec section, and fix the spec where it fails.
   Always ask: can a test be written from every scenario? Can every success criterion be measured? Does any technology
   appear?
7. **Commit locally** as the bot (`run` shows how). Tell the developer in a few lines what the spec says, which answers are
   your assumptions, and what is out of scope.
8. **Go straight on to `plan`** unless a hard stop holds you. The spec has no approval of its own: the developer approves
   it together with the plan.
