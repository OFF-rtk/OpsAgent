# Knowledge base: OpsAgent (working name)

Last updated: 2026-12-23. The working method is built (milestone 0); of the product, the backend
receives Chatwoot's notices and saves them (issue 21); nothing answers them yet.
If code and this file disagree, the code wins: fix this file in the same PR.

## What it is
An AI operations agent for SaaS customer support. A startup connects it to their support inbox and
tools. For each ticket the agent investigates with tools (help docs, the customer's account,
orders and billing, error logs), then resolves it: answers, takes a bounded action (for example a
refund up to a limit), or escalates to a human. Risky actions wait for human approval. Everything is
logged and measurable.

## Why it exists (the developer's goal)
1. **Portfolio for AI-engineering roles**, focused on LLM systems and agents rather than classic ML
   (no feature engineering or training from scratch). The developer wants to show: agents with tools,
   retrieval, evaluation, cost and latency engineering, fine-tuning a small model for a product, safety,
   and production habits.
2. **A pitch to startups**: "here is the thing you'd hire me to build, already working." The intended
   first task at a startup is **shadow mode**: replay a month of their historical tickets read-only and
   report what the agent would have resolved, escalated, cost and got wrong, without sending anything.
3. **Interview readiness**: the developer reviews every PR and must be able to explain every design choice.

## Positioning
Mature products exist (Intercom Fin, Zendesk AI agents, Decagon, Sierra; named from memory, check
current state before citing). OpsAgent is not pitched as a product to buy. It shows the developer can
build and tune this on a startup's *own* stack, data, policies and internal tools.

## Users and actors
| Actor | Who |
|---|---|
| End customer | A customer of the startup who opens a ticket |
| Support agent (human) | Startup staff who approve risky actions and take escalations |
| Support lead / admin | Configures policies, limits, tools and integrations; reads reports |
| Developer / operator | Runs evaluations, shadow-mode reports, deployments |

## Capabilities the project should show (from the planning conversation)
- **Multi-step agent with tools**, exposed through adapters and an MCP server where it fits.
- **Retrieval** over the startup's help docs and policies.
- **Bounded actions**: permissions per action, limits (refund caps), approval queue, audit trail.
- **Shadow / replay mode** over historical tickets, with a report.
- **Evaluation first**: a replayable ticket set with expected outcomes, automated graders checked
  against the developer's judgement, regression runs in CI, adversarial tickets (customers trying to
  manipulate the agent: prompt injection, social engineering for refunds).
- **Fine-tuned small model** for triage and routing (possibly simple replies), measured against a
  large model on quality, cost and latency.
- **Cost and latency engineering**: model routing, caching, token and cost per ticket.
- **Production habits**: tracing, versioned prompts and policies, a deployed demo.
- **Realistic integrations through adapters**: a helpdesk (Zendesk, Intercom or Help Scout), billing
  (Stripe in test mode), a knowledge base. A believable demo company with a few hundred realistic tickets.

## Metrics founders care about (targets to be set in the spec)
Share of tickets fully resolved; share escalated correctly; harmful mistakes (target zero); cost per
ticket compared with a human; time to first response and to resolution.

## Rules every change must keep
- The agent never takes an action outside its permissions; risky actions need a human approval.
- Every action is logged with the evidence, the model, prompt and policy versions behind it.
- Content from customers (ticket text, attachments, fields) is untrusted data and must never be able
  to grant the agent new powers. Lesson carried over from the developer's Sentinel project.
- Test mode only for payments; demo data is synthetic; no real customer data.

## Related projects (for context, not dependencies)
- **Sentinel**: behavioural bot and account-takeover detection with an LLM review step
  that may only explain, never act. Paused; the developer will finish it in a dedicated week.
- **Lucid** (lucid.tricerolabs.com): turns a client call into a build spec with confirmed / inferred /
  unclear points. An extraction product. Paused likewise. OpsAgent must not duplicate it: OpsAgent is
  about agents taking actions over many steps.

## Where things live
| What | Where |
|---|---|
| Repository (local) | `~/Projects/opsagent` (git; on GitHub: `OFF-rtk/OpsAgent`) |
| Agent guide | `.claude/CLAUDE.md` |
| Way of working | `.claude/sdlc.md` |
| Decisions | `.claude/decisions.md` |
| Our plugin: skills, constitution, guard hook, board helper, citation check | `.claude/skills/opsagent-sdlc/` |
| Spec templates (adapted from GitHub Spec Kit, MIT licence beside them) | `.claude/skills/opsagent-sdlc/core/templates/` |
| Milestone specs and plans | `specs/<NNN-name>/` |
| Roadmap: the draft order of the milestones, with the user stories each one finishes | `specs/roadmap.md` |
| An issue's code trace and tasks | `specs/<NNN-name>/issues/<issue>-<slug>/` |
| OpsAgent itself: the API and, later, the worker (D-094) | `backend/`; start with `src/opsagent/api.py` |
| Settings read from the environment; database scripts | `backend/src/opsagent/settings.py`; `backend/migrations/` |
| Module borders (D-066) | `backend/pyproject.toml`, under `tool.importlinter` |
| Receiving Chatwoot's notices, and the story command (`python -m opsagent.story <conversation>`) | `backend/src/opsagent/`: `adapters/helpdesk/`, `tickets/`, `story.py` |
| What starts on the laptop: for now the database, which the tests need too | `compose.yaml` |
| Chatwoot, the helpdesk (D-097): starting it, its invented company and its keys | `helpdesk/`; start with its `README.md` |
| What Chatwoot really does, tried and dated; the script that tries it, and its answers as test examples | `docs/integrations/chatwoot.md`; `trials/chatwoot/` |
| The names of all settings | `.env.example` |
| The checks on every PR (D-096) | `.github/workflows/ci.yml` |
| Architecture; where its facts and patterns come from | `docs/architecture/`, `docs/architecture/sources.md` |
| System design study path and topic logs (developer's learning, improvement points) | `docs/learning/system-design-study.md` |
| PR template | `.github/pull_request_template.md` |

## Accounts and git
- GitHub: personal account **OFF-rtk** via SSH host alias `github-offrtk`
  (`git@github-offrtk:OFF-rtk/<repo>.git`). Plain `github.com` is the work account: never use it here.
- Agents push and commit as OFF-rtk-bot instead (`sdlc.md` → Identities, D-085).
- This repository's local git config sets the developer's personal commit identity. Agents leave it unchanged.

## Status
- Done: folder, git repo, `.claude` methodology files, templates.
- The system design study is finished (`docs/learning/system-design-study.md`); its decisions are in
  `decisions.md`.
- The system spec is clarified (`specs/000-system/spec.md`). The design is approved (`docs/architecture/system-design.md`).
- Now (2026-12-21): the stack is accepted (D-075 to D-082; D-010 closed). Customers write in the helpdesk's chat
  window (D-083, replaces D-019's email). Changed 2026-12-25: the helpdesk is Chatwoot, run by us, not Intercom (D-097);
  the hosted demo is one rented server (D-098). Budget: D-099; no paid purchase before 30 December 2026.
- GitHub is set up (2026-12-21): `OFF-rtk/OpsAgent` is public, `main` is protected (D-084), the machine account
  OFF-rtk-bot does the agents' GitHub work (D-085), and the board is https://github.com/users/OFF-rtk/projects/1
  (D-086, D-087). The developer's SDLC inputs are in `sdlc.md` and D-084 to D-088.
- Milestone 0, the working method itself (`specs/001-working-method/plan.md`): the decisions, the board automation and
  the opsagent-sdlc plugin (D-088) are built; its skills came last.
- Now (2026-12-23): milestone 1, the walking skeleton (`specs/002-walking-skeleton/`): one customer message in, one
  fixed reply out, no model yet (D-090). The backend project and the checks on every PR (issue 20) and Chatwoot on the
  laptop (issue 19) come first. What follows is in `specs/roadmap.md`, a draft order.
