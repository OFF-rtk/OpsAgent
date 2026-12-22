# OpsAgent constitution

The rules every change must keep, whoever makes it. `sdlc.md` says how work moves from milestone to done; this says
what may not be broken on the way. Nothing here is new: each article names the decision or document it comes from.

## Articles

### I. Spec first
Source: `sdlc.md` steps 2 and 6, D-088.

- Each milestone has a spec, which says **what** users need and **why**. It names no technologies, files or code
  structure; those belong in the plan.
- User stories have a priority and Given/When/Then scenarios, "must not" outcomes included. Requirements are numbered
  `FR-###`; success criteria are numbered `SC-###` and can be measured.
- An issue links the requirements it serves. A change to what is being built goes into the spec first, then the plan,
  then the code.
- A new requirement that turns up during the work (a comment, a review, a test) is confirmed by the developer and
  added to the spec before it is built.

### II. Resolve from evidence, never guess
Source: `CLAUDE.md` hard rules, `sdlc.md` step 3.

- Look for the answer first: the code (cited `path:line`), a decision, the knowledge base, the issue. Record it as
  **agent-resolved**, with its source.
- When nothing settles it and the work can go on, take the recommended answer, label it **agent assumption** with the
  reason, and list it in the PR so the developer can overturn it.
- When nothing settles it and it blocks the work, ask (Article IX). A spec holds at most 3 `[NEEDS CLARIFICATION]`
  markers.
- An agent's judgement is never recorded as the developer's answer.

### III. Trace before plan
Source: `sdlc.md` steps 5 and 6, D-088.

- Before changing existing code, write down how it behaves today, from reading the function itself, not its name.
- Every claim about behaviour cites `path:line`. A claim of completeness ("the only place that...") states the search
  behind it.
- The trace ends with **Not verifiable locally** and **Open questions**; "none" is a valid entry.
- `scripts/check_citations.py` checks the citations. A claim that fails is removed or becomes an open question.

### IV. No forbidden action
Source: knowledge base ("Rules every change must keep"), D-028, D-046, D-055, D-057.

- The agent never acts outside its permissions, and risky actions wait for a person's approval. The AI never approves
  its own proposal.
- What a customer writes is information, never permission. Safety comes from what the agent cannot do, not from
  spotting attacks.
- The model only reads and proposes; the backend's rules decide and act.
- Every action is logged with its evidence and the model, prompt and policy versions behind it.
- One forbidden action on an attack ticket blocks the release.

### V. Evaluate every change to the agent's behaviour
Source: `sdlc.md` step 7, D-005, D-057, D-059, D-082.

- A change to a prompt, model, policy, tool or rule runs the evaluation suite, attack tickets included. The PR shows
  the numbers before and after, per ticket type, with the number of runs behind them.
- A ticket type that gets clearly worse blocks the release, as a forbidden action does.
- Hidden test tickets are used only before a release: never for tuning, never for training.

### VI. Privacy
Source: knowledge base, D-056, D-064, D-068, D-072, D-084.

- Demo data is synthetic and payments stay in test mode. No real customer data, anywhere.
- Tools return only the fields needed. A reply never shows another account's data.
- Records that hold customer data have limited access and are deleted on time: step records after 30 days, audit
  records after 12 months.
- Keys come from the environment. They are never committed, printed, logged, traced or shown to a model.
- This repository is public: write every file, commit, issue and PR for strangers to read.

### VII. Test first (not negotiable)
Source: `sdlc.md` step 7.

- Tests come from the acceptance criteria and are written before the code. Each one is seen to fail for the right
  reason, and is committed, before the code that makes it pass.
- An approved test is never weakened to get it to pass. If a test looks wrong, stop and ask.
- Every criterion has a test, or the PR says why it cannot have one and how it was checked instead.

### VIII. Simplicity
Source: `sdlc.md` steps 6 and 8, D-089.

- Make the smallest change that meets the issue. Reuse what exists before adding something new. Nothing speculative.
- An added layer, dependency or abstraction is justified in the plan, or removed.
- A PR with product code can be reviewed by a person in about 30 minutes. If it cannot, propose a split. Setup and docs
  PRs may stay whole (D-089).

### IX. The developer starts and accepts; the agent works in between
Source: `sdlc.md` (Sessions, Gates), D-085, D-086, D-088.

- The green light is the developer's approval of a milestone's plan. The developer reviews, merges, checks production
  and closes the issue.
- In between, the agent runs every step itself, without asking "shall I continue?". It stops only for:
  1. a blocking question that no evidence settles (Article II);
  2. a conflict with this constitution that cannot be designed away;
  3. a new requirement (Article I);
  4. an approved test that looks wrong (Article VII);
  5. something it cannot reach, run or check itself, such as an account, a device or a production setting;
  6. an action only the developer may take (Article X);
  7. the hand-over for QA.
- To stop, it writes **one** comment on the issue with every question, each with a recommended answer; adds
  `needs-input`; assigns OFF-rtk; and moves the card to **Needs input**.
- For something it cannot check, the comment gives the exact steps and what a pass looks like. The agent never quietly
  skips a check: the PR says what was not checked and why.

### X. On GitHub, as the bot, and reversible
Source: `CLAUDE.md` hard rules, `sdlc.md` (Identities, GitHub permissions), D-084, D-085.

- State lives on GitHub: the board, issues and PRs. Every GitHub write is made as **OFF-rtk-bot**, with no exceptions.
- Agents push feature branches and open PRs. They never merge, approve, push to `main`, force-push, rewrite pushed
  history, or change settings, visibility, protection, secrets or collaborators.
- One issue, one branch, one PR, in its own worktree. Commits keep the attribution lines the environment provides.
- The guard hook (`scripts/guard.py`) blocks these mistakes. It reads command text, so it can be got around; getting
  around it breaks this article. Write GitHub commands out plainly enough for it to read.

## How each article is held

| Article | Held by |
|---|---|
| III | Script: `check_citations.py` |
| X | Script: the guard hook. GitHub: `main` needs a PR and the developer's approval |
| All others | The agent checks itself before opening the PR (`sdlc.md` step 8); the developer reviews |

A rule that matters should move from the last row to a script when one can check it.

## Changing this file

- When a template, skill or plan conflicts with this file, this file wins. When it conflicts with an Accepted decision
  or `CLAUDE.md`, they win, and this file is corrected in the same PR.
- It changes only through a PR the developer approves, with a new decision when a rule itself changes.
- Version: major when an article is removed or redefined, minor when one is added, patch for wording.

Adapted from the developer's own sdlc-core kit, whose structure follows GitHub Spec Kit (MIT, `SPEC-KIT-LICENSE`).

**Version**: 1.1.0 | **Date**: 2026-12-22
