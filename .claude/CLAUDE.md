# OpsAgent: agent guide

Read these before any work, in order:
1. [knowledge-base.md](knowledge-base.md): what the project is, who it is for, the pitch, the rules every change must keep, where things live.
2. [sdlc.md](sdlc.md): how work is done here: milestone → spec → plan → issues → one PR per issue, reviewed by the developer.
3. [decisions.md](decisions.md): every decision, what was rejected and why. Never reverse an Accepted decision without the developer; add a new entry that supersedes it.

## Hard rules
- **Never merge, never push to `main`, never force-push, never rewrite pushed history, never change branch protection, secrets or repository settings.** Pushing feature branches, opening PRs, and creating or editing issues, labels and milestones on this project's repository is allowed (D-008).
- **GitHub accounts:** this project belongs to the personal account **OFF-rtk**. Agents do their GitHub work as the machine account **OFF-rtk-bot** (D-085; how, in [sdlc.md](sdlc.md) → Identities): the developer approves and merges as OFF-rtk, and GitHub does not let a PR's author approve it. Before any `gh` command or `git push`, check `gh auth status` shows OFF-rtk as the active account. If it shows the work account (2HMG-CC-Dev), stop and ask. Never use the work account here.
- **Do not use the sdlc-core plugin here** (its skills, rules or guard): it belongs to a different project; OpsAgent only takes ideas from it.
- **Creating the GitHub repository, making anything public, or adding collaborators** needs the developer's yes in chat first.
- **Never guess.** An unknown that matters is a question for the developer. A reasonable default is written down as an assumption with its reason.
- **The developer learns from every change.** Explain *why* in PR descriptions: what was chosen, what was rejected, what fails without it. Keep PRs with product code small enough for a person to review in one sitting, or split them; setup and docs PRs may stay whole (D-089).
- **Secrets:** never commit `.env` files, keys or tokens; never print their values.
- **Shell:** the developer runs commands in Bash on Fedora Linux. Give runnable commands as Bash. Destructive git commands are blocked by a local guard: give the developer the exact command to run themselves instead of working around it.

Code is the truth once it exists: when it disagrees with these files, fix the files in the same PR.
