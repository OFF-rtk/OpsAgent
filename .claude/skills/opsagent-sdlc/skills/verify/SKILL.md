---
name: verify
description: Prepares the developer's production check after a merge. Confirms the merge landed as expected, then gives the exact steps to run, what a pass looks like, and what to do when it fails. Use when a PR has been merged, a card is in Production verification, or the developer asks how to check it.
---

# verify: after the merge

Rules: `core/constitution.md` (Article IX) and `.claude/sdlc.md` (The board, Production verification). Where this file
differs, they win. The developer does the check and closes the issue; you prepare it and stay for what fails.

## Inputs
- A merged PR and its issue `<N>`, card in Production verification.
- The PR's "After the merge" section and the issue's production verification line in the plan.

## Outputs
- Steps the developer can run as they are, in PowerShell, each with what they should see.
- When it fails: the failure written on the issue, and a proposal for what to do.

## Board moves
None of yours when all is well: merging moves the card to Production verification, closing the issue moves it to Done.

## Hard stops
- **Never close the issue.** Closing it is the developer saying "it works where it runs".
- **Never call something verified that only ran on your side.** Your own check is a help, not the verification.
- **A fix is a new issue and a new PR.** A merged PR is finished, and undoing one is the developer's choice.

## Steps
1. **Did the merge land?** The PR is merged, the issue still open, the card in the right place:
   ```bash
   gh pr view <PR> --repo OFF-rtk/OpsAgent --json state,mergedAt,mergeCommit
   gh issue view <N> --repo OFF-rtk/OpsAgent --json state,assignees
   python .claude/skills/opsagent-sdlc/scripts/board.py show
   ```
   If the automation failed, move the card yourself, assign the developer, and say so:
   ```bash
   GH_TOKEN=$(gh auth token --user OFF-rtk-bot) gh issue edit <N> --repo OFF-rtk/OpsAgent --add-assignee OFF-rtk --remove-assignee OFF-rtk-bot
   python .claude/skills/opsagent-sdlc/scripts/board.py move <N> "Production verification"
   ```
   If the issue was closed by the merge, tell the developer; they reopen it.
2. **Where it runs**, by what exists today:

   | What changed | Where to check it |
   |---|---|
   | The way of working (plugin, hooks, settings, docs) | The main folder after a pull, in a **new** session: skills and hooks load when a session starts |
   | GitHub automation | A real event on GitHub |
   | Product, hosted demo online | The demo, once it has deployed this merge |
   | Product, no demo yet | The production-like local run in `.claude/sdlc.md`. While there are no container images: the project's start command with production settings. Say that this is the weaker check |

3. **Give the steps**, at most 10, starting from this one. Include one thing that must **not** happen. For each step:
   what to do, what a pass looks like.
   ```powershell
   git -C E:\OpsAgent pull
   ```
4. **Ask one question**: did it pass?
   - **Yes**: ask the developer to close the issue on GitHub. Then offer the command that removes this issue's worktree,
     for them to run.
   - **No**: get the exact output, find the cause, and write both on the issue as the bot. Recommend one: a new issue to
     fix it (normal), or a PR that undoes the merge (when `main` is unusable). Create it only on the developer's yes. The
     first issue stays in Production verification until the fix is verified.
   ```bash
   GH_TOKEN=$(gh auth token --user OFF-rtk-bot) gh issue comment <N> --repo OFF-rtk/OpsAgent --body-file <file>
   ```
