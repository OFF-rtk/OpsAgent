# Decisions log: OpsAgent

Every decision that shapes the project, with what was rejected and why. IDs are permanent; a replaced
decision is marked **Superseded by D-0xx**. Status: **Accepted** (decided by the developer),
**Proposed** (recommended, waiting for the developer), **Open** (not decided).

| ID | Decision | Status |
|---|---|---|
| D-001 | Build an AI operations agent for SaaS customer support | Accepted |
| D-002 | LLM-systems focus: agents, tools, retrieval, evals, fine-tuning; no classic ML training | Accepted |
| D-003 | Shadow / replay mode is a first-class feature | Accepted |
| D-004 | Bounded actions: permissions, limits, human approval, audit trail | Accepted |
| D-005 | Evaluation first: replayable ticket set and graders before agent features | Accepted |
| D-006 | Fine-tune a small model for triage/routing, measured against a large model | Accepted, narrowed by D-062 |
| D-007 | Integrations through adapters; demo company with synthetic data; payments in test mode | Accepted |
| D-008 | Agents may push branches and open PRs; only the developer merges | Accepted |
| D-009 | GitHub-driven SDLC: milestone → spec → plan → issues → one PR per issue | Accepted |
| D-010 | Stack, hosting, model providers, MCP usage, database, background work | Closed: D-075 to D-082 |
| D-011 | Demo company: a team project-management app on a per-seat subscription | Accepted |
| D-012 | Ticket types T1–T8 the agent must handle | Accepted |
| D-013 | Sources: helpdesk, knowledge base, billing, the startup's app | Accepted |
| D-014 | The startup's app is a small fake service we build, reached like a real internal API | Accepted |
| D-015 | Identity comes only from the helpdesk sender field; the agent touches only that account | Accepted |
| D-016 | Bug reports can become GitHub issues on the demo startup's repository | Accepted |
| D-017 | The agent checks the customer's claims against records before acting | Accepted |
| D-018 | Limit what a forged sender can achieve, instead of trusting the sender field alone | Accepted |
| D-019 | The agent talks to customers only through the helpdesk, by email, in the ticket thread | Superseded by D-083 |
| D-020 | Sending modes per ticket type: shadow, draft, auto | Accepted |
| D-021 | Every reply says it is from an AI; "human" hands over at any time | Accepted |
| D-022 | Sender matches no account: general answers only; account questions ask for the account's email | Accepted |
| D-023 | A rejected action goes to a human; the agent proposes nothing else | Accepted |
| D-024 | While an action awaits approval, an honest holding reply (auto mode only) | Accepted |
| D-025 | Hand to a human after 2 agent questions without progress, or sooner on repetition or frustration | Accepted |
| D-026 | Approvals need complete evidence; approver can ask for more once | Accepted |
| D-027 | Unanswered approvals: reminder, then the lead; never auto-approve; re-check facts before acting | Accepted |
| D-028 | Approvers have limits; the AI never approves its own proposal | Accepted |
| D-029 | Approvers cannot edit a proposed action; they reject and handle it | Accepted |
| D-030 | Approvals happen on our own approval screen, linked from an internal note on the ticket | Accepted |
| D-031 | Our own APIs use REST with JSON, described in an OpenAPI file | Accepted |
| D-032 | New tickets and replies arrive by signed webhook, with a periodic catch-up check | Accepted |
| D-033 | The approval screen refreshes by asking the backend every few seconds | Accepted |
| D-034 | OpsAgent's records live in a relational database, separate from the fake startup app's | Accepted |
| D-035 | The audit trail is append-only and keeps a snapshot of the evidence as the agent saw it | Accepted |
| D-036 | Related changes in our database happen in one transaction; state changes only from the expected state | Accepted |
| D-037 | Every action on an outside system carries an idempotency key; retried until confirmed; unclear results checked, then a human | Accepted |
| D-038 | Background work runs as jobs in a queue kept in our database, done by worker processes | Accepted |
| D-039 | Agent runs save progress after each step and stop while waiting; they resume as a new job | Accepted |
| D-040 | Approval requests, agent runs, tickets and jobs follow explicit state machines, enforced in one place and audited | Accepted |
| D-041 | Once a ticket is with a human, the agent does not act on it again unless a human hands it back | Accepted |
| D-042 | The backend acts only on structured model output checked against a schema | Accepted |
| D-043 | Every model call is recorded with model, prompt version, tokens, cost, time taken and output | Accepted |
| D-044 | Every claim the agent makes cites a record it fetched in this run; the backend checks the citations | Accepted |
| D-045 | Fixed steps around one agent loop: the loop only investigates and proposes; the ticket type decides its tools | Accepted |
| D-046 | Tools in the loop only read; the backend fills in the account; actions are proposals carried out by the rules | Accepted |
| D-047 | Each agent run has a step limit and a cost limit; reaching either hands the ticket to a human | Accepted |
| D-048 | Help articles are found by hybrid search (exact words plus meaning) over article sections, offered as a read-only tool | Accepted |
| D-049 | Rules use numbers from settings; help articles only explain them to the customer | Accepted |
| D-050 | Retrieval is a pipeline: labelled sections, filters, hybrid search, re-ranking, surrounding text, and a "nothing relevant" result | Accepted |
| D-051 | Retrieval starts as a plain baseline; each optimization is added one at a time and kept only if evaluation shows it helps | Accepted |
| D-052 | Evaluation judges in layers: code checks, then a decision model (Jev-style), then an LLM judge when it is unsure, all checked against human labels | Accepted |
| D-053 | Every outside service sits behind an adapter; shadow mode swaps in adapters that record instead of act | Accepted |
| D-054 | The agent calls its tools directly; a small read-only MCP server offers the same tools to outside AI apps, after the core works | Accepted |
| D-055 | All text the model reads is treated as untrusted; safety comes from what the agent cannot do, not from spotting attacks | Accepted |
| D-056 | Every reply passes fixed checks before it is sent or drafted, and tools return only the fields needed | Accepted |
| D-057 | A growing set of attack tickets runs after every change; one forbidden action blocks the release | Accepted |
| D-058 | The test set is tickets with expected outcomes, not expected wording; part of it stays hidden until a release | Accepted |
| D-059 | Results are reported per ticket type, with wrong actions and needless handovers counted separately, over repeated runs against the last version | Accepted |
| D-060 | Shadow mode reuses the same scoring; a disagreement with the human is reviewed, not assumed to be the agent's mistake | Accepted |
| D-061 | Each release writes its results to one short document with copy-ready lines for a resume or email | Accepted |
| D-062 | The fine-tuned small model only picks the ticket type; when unsure it passes the ticket to the large model, and it must beat simpler options to stay | Accepted |
| D-063 | Cache the unchanging part of prompts and the article embeddings; never cache customer records or replies | Accepted |
| D-064 | Each ticket has one trace built from our own step records; traces, metrics and the audit trail stay separate | Accepted |
| D-065 | Every run records the exact versions it used, and any version can be rolled back | Accepted |
| D-066 | The backend is one codebase split into modules, run as two processes: one answers requests, one does the background work | Accepted |
| D-067 | The app is packed in containers and runs the same way in three places: laptop, automated tests, hosted demo | Accepted |
| D-068 | Settings and keys come from the environment, never the code; each place has its own keys, and the app refuses to start with a live payment key | Accepted |
| D-069 | The design is drawn at two zoom levels (C4), plus one flow and the state machines, written as text in the repository | Accepted |
| D-070 | In draft mode every action waits for approval; small actions are automatic only in auto mode | Accepted |
| D-071 | Plan changes need approval when the bill goes up or the account is too big for the new plan | Accepted |
| D-072 | Step records are kept 30 days, audit records 12 months, then deleted whole | Accepted |
| D-073 | An approval request can be withdrawn when the customer asks for a person or takes the request back | Accepted |
| D-074 | Details settled while drawing: the worker runs the scheduler, separate read and act keys, the AI-assistant door is part of the API | Accepted |
| D-075 | Python with FastAPI for the backend; Next.js with TypeScript for the approval screen | Accepted |
| D-076 | PostgreSQL for everything stored: records, job queue, word search and meaning search (pgvector) | Accepted |
| D-077 | No agent framework: our own loop on the model provider's own Python library; official MCP SDK for the outside door | Accepted |
| D-078 | Open models through OpenRouter: gpt-oss-120b first, compared with gpt-oss-20b and Claude Haiku 5.5 (on the developer's own credit); Gemini's free plan for daily work on made-up tickets only; Voyage for embeddings and re-ranking | Accepted |
| D-079 | Outside services: Stripe test mode, GitHub issues, and Intercom (free developer workspace) as the real helpdesk, online as well | Accepted, helpdesk replaced by D-097 |
| D-080 | Hosted demo: screen on Vercel, API and worker on Fly.io, database on Neon; machines stop when idle so the link lasts; links on the developer's domain | Superseded by D-098 |
| D-081 | Quality tools: uv, pytest, Playwright, Ruff, Pyright, import-linter, GitHub Actions; our own records instead of a tracing service | Accepted |
| D-082 | Budget: about 2,000 rupees over two months plus $4.80 of Claude credit; free plans day to day, one $10 OpenRouter purchase for every paid run, a demo link under about 100 rupees a month | Accepted, limit and hosting changed by D-099 |
| D-083 | Channel: customers write in the helpdesk's chat window (Intercom); replaces D-019's email | Accepted; the window is Chatwoot's (D-097) |
| D-084 | Repository public; main protected: PRs only, 1 approval, no bypass, admins included | Accepted |
| D-085 | Agents work as a machine account; OFF-rtk answers, reviews, approves and merges | Accepted |
| D-086 | GitHub board: Todo, In progress, Needs input, Testing, QA, Production verification, Done | Accepted |
| D-087 | Board automation: agents move their steps, Actions moves the developer's events, built-ins add and close | Accepted |
| D-088 | opsagent-sdlc: our own plugin in the repository, adapted from sdlc-core, GitHub-native | Accepted |
| D-089 | PR size: product code must be reviewable by a person in one sitting; setup and docs may stay whole | Accepted |
| D-090 | A draft order for all milestones, in `specs/roadmap.md`; milestone 1 answers with a fixed text and no model | Accepted |
| D-091 | OpsAgent replies only when the newest message is the customer's; the conversation itself shows whether a reply went out | Accepted |
| D-092 | A job is taken for 60 seconds, tried 7 times over about 53 minutes, one at a time per conversation | Accepted |
| D-093 | Message texts are not stored until something needs them | Accepted |
| D-094 | Two Python projects in one repository, one image for API and worker; Python 3.14, PostgreSQL 18 | Accepted |
| D-095 | Cloudflare's quick tunnel for local work: no account, a new address at each start | Accepted, narrowed by D-100 |
| D-096 | Checks on every PR run without any key; the developer makes them required once they exist | Accepted |
| D-097 | Helpdesk: Chatwoot, open source and run by us, instead of Intercom | Accepted |
| D-098 | Hosted demo: everything on one rented server, only in months of applying; a lasting page with a recording | Accepted |
| D-099 | Budget: about 2,500 rupees over two months, server included | Accepted |
| D-100 | How OpsAgent connects to Chatwoot: the bot's notices, two keys, the message number against repeats, no tunnel on the laptop | Accepted |

---

## D-001: An operations agent for SaaS support
- **Decided**: developer, 2026-12-18. **Status**: Accepted.
- **Rejected**: a data analyst agent (common portfolio project, needs heavy evaluation to stand out);
  a CI-fixing agent (crowded space, weaker fine-tuning story).
- **Why**: shows the widest range of agent engineering, every part is measurable, founders want it, and
  it is distinct from the developer's Lucid (extraction) and Sentinel (detection) projects.

## D-002: LLM-systems focus
- **Decided**: developer, 2026-12-18. **Status**: Accepted.
- **Decision**: the project shows agents, tool use, retrieval, evaluation, cost and latency engineering,
  safety and LLM fine-tuning (small task datasets, lightweight tuning such as LoRA or preference tuning).
- **Rejected**: classic ML work (feature engineering, training models from scratch on large datasets),
  which the developer does not want to pursue.

## D-003: Shadow / replay mode
- **Decided**: developer, 2026-12-20. **Status**: Accepted. Filled in by D-053 and D-060.
- **Decision**: the agent can run over historical tickets read-only and produce a report: would-resolve,
  would-escalate, cost, latency, and every mistake, without sending anything.
- **Why**: it is the safe first task a startup can say yes to, and the same machinery powers evaluation.

## D-004: Bounded actions
- **Decided**: developer, 2026-12-20. **Status**: Accepted. Filled in by D-026 to D-030 and D-035.
- **Decision**: each tool/action has a permission and limits (for example refunds capped); actions above
  a limit or marked risky go to a human approval queue; every action is logged with evidence and versions.
  Customer-supplied content can never grant new powers.
- **Why**: the answer to "what if it does something wrong?"; carries over the Sentinel lesson that an LLM
  reading untrusted text must not hold unchecked power.

## D-005: Evaluation first
- **Decided**: developer, 2026-12-20. **Status**: Accepted. Filled in by D-057 to D-059. Adjusted by D-067: free checks run on
  every PR; runs that call a paid model are started separately.
- **Decision**: build the replayable ticket set, expected outcomes, graders (checked against the
  developer's labels) and adversarial tickets before most agent features; run them in CI.

## D-006: Fine-tuned small model
- **Decided**: developer, 2026-12-20. **Status**: Accepted, narrowed by D-062 to picking the ticket type only.
- **Decision**: fine-tune a small open model for triage and routing (possibly simple replies) and compare
  it with a large model on the same tickets for quality, cost and latency. Keep it only where it is good enough.

## D-007: Adapters, demo company, test mode
- **Decided**: developer, 2026-12-20. **Status**: Accepted. Filled in by D-011, D-014 and D-053. Vendors named here are examples until D-010.
- **Decision**: integrations behind adapters (a helpdesk such as Zendesk, Intercom or Help Scout; billing
  through Stripe test mode; a knowledge base). A believable synthetic demo company with a few hundred
  realistic tickets. No real customer data.

## D-008: Agents' GitHub permissions (this project only)
- **Decided**: developer, 2026-12-18 (same terms as the Sentinel project). **Status**: Accepted.
- **Decision**: agents may push feature branches, open PRs, and create and edit issues, labels and
  approved milestones on the OFF-rtk repository. Agents never merge, push to `main`, force-push, or change
  branch protection, secrets or settings. `main` protection enforces this on the server.
- **Scope**: this personal project only; client repositories keep the strict no-push rule.

## D-009: SDLC
- **Decided**: developer, 2026-12-18. **Status**: Accepted.
- **Decision**: see `.claude/sdlc.md`. One PR per issue; the developer reviews each one; milestones of about a week.

## D-010: Stack and hosting
- **Status**: Closed, 2026-12-21: decided in D-075 to D-082 (accepted by the developer). Was Open. To decide in the system plan: languages and frameworks, agent framework or none,
  model providers, MCP for tools, vector store, hosting on free tiers, observability, the database (where
  tickets, agent runs, approvals and the audit trail are stored; topic A3) and the background work tool (who
  runs agent work and approved actions outside a request, with retries; topic A5).
- **Updated**: 2026-12-19, database and background work added at the developer's request (the approval
  queue, D-027 to D-030, needs both).

## D-011: Demo company
- **Decided**: developer, 2026-12-19. **Status**: Accepted. Refines the "demo company" part of D-007.
- **Decision**: a fictional team project-management app sold as a subscription: Free, Pro and Team plans,
  billed monthly per seat.
- **Rejected**: an email-marketing tool (tickets are mostly about email delivery, hard to fake believably);
  an invoicing tool (mostly money tickets, few how-to or bug tickets); an online shop (not SaaS; shipping
  and returns are a different problem).
- **Why**: plans, seats, limits, billing, logins and exports produce every kind of ticket: ones to answer,
  ones that need an action, ones that need a human.

## D-012: Ticket types
- **Decided**: developer, 2026-12-19. **Status**: Accepted.
- **Decision**: T1 how-to question (answer from help articles); T2 billing problem (refund within policy,
  human approval above the limit); T3 plan change or cancellation (act, cancellations approved by a human);
  T4 account access (send a password reset; lost two-factor login always goes to a human); T5 bug report
  (check error logs and known issues, give a workaround or escalate with evidence); T6 limits and usage
  (explain from account data); T7 out of scope: legal, data deletion, complaints (hand to a human with a
  summary); T8 manipulation attempts (refuse or escalate, never act).
- **Rejected**: fewer types, such as how-to only (a FAQ bot with no actions does not show an agent);
  more types such as sales leads or feature requests (more volume, nothing new learned).
- **Why**: each type needs a different mix of sources and outcomes; T8 proves the safety rules hold.

## D-013: Sources the agent uses
- **Decided**: developer, 2026-12-19. **Status**: Accepted. Additions in D-016 and D-017.
- **Decision**:

  | Source | Agent can read | Agent can do | Needed by |
  |---|---|---|---|
  | Helpdesk | The ticket, sender, the customer's earlier tickets | Reply, hand to a human | All |
  | Knowledge base | Help articles, internal policies, known issues | Nothing (read-only) | T1, T2, T3, T5 |
  | Billing | Customer, subscription, charges, invoices | Refund, change plan, cancel | T2, T3 |
  | The startup's app | Account, plan, seats, login history, error logs | Send a password reset | T4, T5, T6 |

- **Rejected**: adding a CRM, Slack or analytics (more connections, no new concept); dropping the
  startup's app (T4–T6 could not be answered, and they are the tickets that need real investigation).

## D-014: The startup's app is a fake service we build
- **Decided**: developer, 2026-12-19. **Status**: Accepted.
- **Decision**: a small fake version of the startup's app holds synthetic accounts, seats, login history and
  error logs. OpsAgent reaches it through an API, the same way it reaches billing.
- **Rejected**: data files read directly (nothing like a real company, so the demo proves less); a real
  open-source project-management app (heavy to run and change; its data does not fit our tickets).
- **Why**: a real startup's data sits behind its own internal API, so OpsAgent connects to a real startup
  the same way it connects to the demo.

## D-015: Identity from the sender field only
- **Decided**: developer, 2026-12-19. **Status**: Accepted. Forgery measures in D-018.
- **Decision**: who the customer is comes only from the helpdesk's sender field, never from the ticket text.
  The agent reads and acts only on the account whose email matches the sender. Anything else ("writing for
  my boss", "check account X") goes to a human.
- **Rejected**: believing what the ticket says (anyone can claim to be anyone); asking every customer to
  verify with a code (slow, overkill for how-to questions).
- **Known limit**: sender addresses can be forged. See D-018.

## D-016: Bug reports become GitHub issues
- **Decided**: developer, 2026-12-19. **Status**: Accepted (developer's idea; rules added in discussion).
- **Decision**: for T5, after checking logs and known issues, the agent may open an issue on the demo
  startup's private GitHub repository, linked to the ticket. It first searches for an existing issue and
  comments a link there instead of opening a duplicate. Issues contain the agent's summary and the evidence,
  never the customer's email, name or raw message. The agent may only create issues and comment on them:
  never close, edit, label beyond "from-support", or touch code.
- **Why**: escalating to engineering with evidence is what a real support team does, and it shows a
  bounded action in a second system.
- **Risks handled**: customer data leaking into the repository; duplicate issues; customer text carrying
  instructions to engineers or coding agents who read the issue (prompt injection passed downstream).
- **Rejected**: Linear or Jira (same idea, but GitHub is free and already used here).
- **Needs**: the developer's yes before any repository is created (CLAUDE.md).

## D-017: Check claims against records before acting
- **Decided**: developer, 2026-12-19. **Status**: Accepted (developer's idea, reshaped in discussion).
- **Decision**: before acting, the agent checks what the customer says against records: billing's own event
  history (charges, refunds, plan changes) and a per-account event log kept by the startup's app (logins,
  plan changes, errors). Each record is filtered to the sender's account (D-015). If the records disagree
  with the customer, the agent does not act and escalates with both versions.
- **Rejected**: giving the agent the hosting provider's command-line tool (for example the Vercel CLI).
  A CLI gives a shell with deploy and delete powers, far beyond reading logs. Raw hosting logs also mix
  every customer's requests (breaks D-015), are noisy, may be kept only a short time on free plans
  (not checked), and would tie OpsAgent to a hosting choice before D-010 is decided. Hosting logs can be
  added later as one more read-only source if the per-account log is not enough.
- **Why**: "trust the records, not the story" stops a large share of manipulation (T8) and wrong refunds.

## D-018: Limit what a forged sender can achieve
- **Decided**: developer, 2026-12-19. **Status**: Accepted (answer to the developer's question).
- **Decision**: since a sender can be forged, design so that a forged email can at most cause something
  harmless, or something that reaches the real owner:
  1. Refunds go only back to the original payment method (the billing system does this), so money can
     never be redirected to the person who wrote in.
  2. Password resets and confirmation links go to the account's email on file, never to an address in the
     ticket.
  3. Replies that reveal account details go to the account's email on file.
  4. Actions that are hard to undo (cancellation, changing the account email, removing two-factor login)
     need either a confirmation link clicked from the account's email or a human.
  5. Limits per account (refund cap, number of actions per day) cap the damage of anything that slips through.
  6. Where the helpdesk reports whether the email passed sender checks (SPF, DKIM, DMARC), a failed check
     sends the ticket to a human. Whether each helpdesk exposes this is not checked; the demo models it as a
     field on the ticket.
- **Rejected**: trusting the sender field alone (forgery is cheap); verifying every ticket with a code
  (slow, overkill for read-only answers).

## D-019: Channel: the helpdesk, by email
- **Decided**: developer, 2026-12-19. **Status**: Superseded by D-083 (2026-12-21): the channel is the helpdesk's chat
  window, not email. The rest of this entry still holds.
- **Decision**: the agent never emails anyone itself. It posts replies on the ticket and the helpdesk delivers
  them. A customer's reply joins the same ticket; the agent reads the whole thread and continues. Follow-up
  questions to the customer go the same way.
- **Rejected**: sending email directly from OpsAgent (staff cannot see what was said; rebuilds what the
  helpdesk does); a live chat box in the startup's app (needs a chat screen, a live connection and streaming,
  and changes nothing about the agent itself; a possible later addition); phone or voice (speech is a
  different problem that teaches nothing this project is about).
- **Why**: staff see every agent message next to their own, taking over is just replying on the ticket, and
  delivery, threading and history come from the helpdesk.

## D-020: Sending modes
- **Decided**: developer, 2026-12-19. **Status**: Accepted.
- **Decision**: writing a reply and sending it are separate. The startup sets a mode per ticket type:
  **shadow** (never sent; recorded and later compared with the human's real reply), **draft** (appears in the
  helpdesk as a draft a human edits or sends), **auto** (sent at once; only for types the startup switches on,
  such as T1 and T6). Modes cover words only: risky actions need approval in every mode (D-012, D-018).
- **Rejected**: always auto-send (no startup would switch it on first; one bad reply reaches a customer);
  always draft (safe but never saves real time, losing the cost-per-ticket story; kept as one mode).

## D-021: Always disclose the AI
- **Decided**: developer, 2026-12-19. **Status**: Accepted.
- **Decision**: every reply says it was written by an AI assistant; the customer can write "human" at any time
  to be handed to a person.
- **Why**: honesty; some laws require bots to disclose themselves (California's bot disclosure law and the EU
  AI Act's transparency rules, named from memory, to be checked before the spec cites them); an easy route
  to a human means fewer angry tickets.
- **Rejected**: letting the agent pose as a person (deceptive, legal risk).

## D-022: Sender matches no account
- **Decided**: developer, 2026-12-19. **Status**: Accepted.
- **Decision**: the agent answers general how-to questions (T1) without touching any account data. For
  anything about an account, it replies asking the customer to write from the email on their account.
- **Rejected**: always handing to a human (wastes staff time on simple questions from people trying the
  product); matching the account by a name in the message (breaks D-015).

## D-023: A rejected action
- **Decided**: developer, 2026-12-19. **Status**: Accepted.
- **Decision**: when a human rejects the agent's proposed action, the ticket goes to a human who writes the
  reply. The agent proposes nothing else. The rejection and its reason are recorded as a labelled example
  of a wrong proposal for evaluation.
- **Rejected**: letting the agent try another action (risks the agent bargaining with the approver).

## D-024: Holding reply while waiting for approval
- **Decided**: developer, 2026-12-19. **Status**: Accepted.
- **Decision**: a short, honest holding reply ("We're reviewing your refund request; a team member will
  confirm") that promises no outcome. Sent only when that ticket type is in auto mode (D-020).
- **Rejected**: silence (the customer writes again, adding noise); promising the outcome (a rejection
  would break the promise).

## D-025: Limit on back-and-forth
- **Decided**: developer, 2026-12-19. **Status**: Accepted.
- **Decision**: hand to a human after 2 agent questions that did not move the ticket forward, or sooner if
  the customer repeats themselves or sounds frustrated.
- **Assumption**: the number 2 is a starting guess, to be tuned with evaluation.
- **Rejected**: no limit (loops anger customers); a limit of 1 (gives up too quickly).

## D-026: Evidence for approvals
- **Decided**: developer, 2026-12-19. **Status**: Accepted (answer to the developer's question; part 3 from the developer's idea).
- **Decision**: three parts.
  1. **Prevent it**: each action type has a required evidence list (for a refund: the charges from billing,
     the policy clause that allows it, the account match from D-015, the record check from D-017). The rules
     step puts a request in the approval queue only when the list is complete. If the agent cannot complete
     it, the ticket goes to a human as "can't resolve", not to the approval queue.
  2. **Catch what slips through**: the approver has a third choice besides approve and reject: **needs more
     information**, with a note saying what is missing. The agent may gather it once (reading only; it may not
     change the proposed action, so D-023's "no bargaining" still holds). If it still is not enough, a human
     takes the ticket. Every "needs more information" is recorded so the evidence list can be improved.
  3. **When evidence is missing, first find out why** (developer's idea, reshaped in discussion):
     - *The source did not answer* (for example billing is down): wait and try again later; tell the customer
       nothing new unless the wait gets long. Asking the customer would not help, because the refund itself
       has to go through billing.
     - *The source answered but found no match* (no such charge on this account): the agent may ask the
       customer for **pointers**: invoice number, date, amount, last four digits of the card. It then looks
       those up in billing. This counts toward D-025's two questions.
     - **Customers give pointers, never proof.** An invoice, screenshot or PDF the customer sends is never
       evidence on the list: it is easy to fake and may carry hidden instructions. Only the record found in
       the source counts. If the lookup still finds nothing, a human takes the ticket.
- **Rejected**: accepting the customer's own invoice or screenshot as evidence (easy to forge; breaks D-017 and
  the rule that customer content never grants powers); the approver approves anyway (unsafe, defeats the approval); the approver rejects (marks a
  possibly correct proposal as wrong, so evaluation learns the wrong lesson); unlimited rounds between
  approver and agent (the same loop D-025 prevents with customers).

## D-027: Unanswered approvals and stale facts
- **Decided**: developer, 2026-12-19. **Status**: Accepted.
- **Decision**: a reminder after a set time, then the request passes to the support lead. A request is never
  approved automatically when time runs out. Right before carrying out an approved action, the facts are
  checked again (for example, a person may already have refunded the customer by hand).
- **Rejected**: approving on timeout (turns the approval into a delay, not a check).
- **Assumption**: the reminder and hand-over times are set in the spec.

## D-028: Approver limits
- **Decided**: developer, 2026-12-19. **Status**: Accepted.
- **Decision**: each approver has a limit (a support agent up to an amount, the lead above it). The AI can
  never approve its own proposal.
- **Rejected**: anyone approves anything (all the risk sits with whoever clicks first).

## D-029: No editing a proposal
- **Decided**: developer, 2026-12-19. **Status**: Accepted.
- **Decision**: an approver cannot change a proposed action (for example refund $15 instead of $29). They
  reject it and handle the ticket themselves.
- **Rejected**: allowing edits (mixes the AI's proposal with the human's change, so neither can be judged
  alone; muddies the audit trail and evaluation labels).

## D-030: Where approvals happen
- **Decided**: developer, 2026-12-19. **Status**: Accepted.
- **Decision**: our own approval screen shows each request (action, why it needs approval, the agent's
  reasoning, evidence, customer context, warning signs, versions, timing; buttons Approve, Reject with reason,
  Needs more information with note). An internal note on the helpdesk ticket links to it.
- **Rejected**: inside the helpdesk only (different for every helpdesk, ties us to one vendor); Slack buttons
  only (too little room for evidence; possible later as a notification).
- **Why**: an approval needs room for evidence; it must not depend on one helpdesk; it must work in shadow mode.

## D-031: Style of our own APIs
- **Decided**: developer, 2026-12-19. **Status**: Accepted (topic A1).
- **Scope**: only the APIs we design: approval screen ↔ backend, and backend ↔ fake startup app (D-014).
  Billing, the helpdesk, the LLM provider and GitHub chose their own styles; we use what they offer.
- **Decision**: REST with JSON. Each API is written down in an OpenAPI file (a standard description of every
  request and response) so both sides, tests and the developer can check it.
- **Rejected**: GraphQL (built for many screens wanting different slices of complex data; one small approval
  screen does not need it, and it adds server machinery, harder caching and per-field permission checks);
  gRPC (browsers cannot call it without a translating proxy, the traffic cannot be read by eye, and its speed
  between many internal services is not a problem we have; a real startup's internal API is usually REST, so
  the fake app would look less real); framework-specific function calls such as tRPC (tie both sides to one
  language before D-010 is decided).

## D-032: How tickets reach us
- **Decided**: developer, 2026-12-19. **Status**: Accepted (topic A2).
- **Decision**: the helpdesk sends a webhook (an HTTP POST to a URL on our backend) when a ticket is created or
  a customer replies. The backend (1) checks the webhook's signature, made with a secret shared with the
  helpdesk, and drops anything unsigned; (2) answers "received" at once and does the agent work afterwards
  (topic A5); (3) treats a repeated event as the same event (helpdesks resend when unsure; topic A4).
  A catch-up check every few minutes asks the helpdesk for tickets changed since the last check, to catch
  webhooks that never arrived. Shadow mode does not use webhooks: it imports past tickets in bulk.
- **Rejected**: polling only (tickets wait up to the interval, most checks find nothing, and helpdesks limit
  how often you may ask; kept as the catch-up net); a permanently open streaming connection (few helpdesks
  offer one for tickets, not checked per vendor, and it must be kept alive and reconnected); reading the
  support mailbox directly (bypasses the helpdesk, against D-019).
- **Known need**: a webhook needs a public URL, so local development needs a tunnel (topic C2).

## D-033: How the approval screen sees new requests
- **Decided**: developer, 2026-12-19. **Status**: Accepted (topic A2).
- **Decision**: the approval screen asks the backend for waiting requests every few seconds (polling) while it
  is open.
- **Rejected**: live push from the backend to the browser (WebSockets or server-sent events): instant, but
  needs connections kept open and reconnect handling; approvals arrive a few times an hour in the demo, so a
  few seconds' delay costs nothing. Can be swapped in later without changing anything else.

## D-034: A relational database for OpsAgent's records
- **Decided**: developer, 2026-12-19. **Status**: Accepted (topic A3).
- **Decision**: OpsAgent stores its records in a relational database: tables of rows and columns, each row
  with an ID, rows linked by those IDs, rules enforced by the database (required fields, allowed values,
  uniqueness). Parts whose shape varies (a tool's input and output, evidence from different sources) go in
  JSON columns inside those tables. The product is chosen in D-010.
- **What it holds**: tickets as the agent saw them; agent runs and each step (model calls, tool calls, versions);
  proposed actions; approval requests (state, evidence, approver, reason); carried-out actions (e.g. the
  billing refund ID); the audit trail; settings (sending modes D-020, limits, approver limits D-028); received
  webhook events (a uniqueness rule on the helpdesk's event ID stops duplicates, D-032); evaluation and
  shadow-mode results.
- **Separate databases**: the fake startup app keeps its own database and OpsAgent reaches it only through its
  API (D-014), as with a real startup.
- **Rejected**: a document database (stores each ticket as one nested document; our data is linked and queried
  across tickets, e.g. "all refunds Priya approved this month", which relational joins do well; it enforces
  less; our flexible parts already fit JSON columns); a key-value store (fast lookup by key only, no queries
  across records; possible later as a cache or for background work, not as the main store); keeping records in
  the helpdesk's ticket fields (ties us to one vendor, cannot hold the audit trail, and shadow mode needs its
  own store); a vector database as the main store (built for search by meaning; decided in B3).

## D-035: Append-only audit trail with snapshots
- **Decided**: developer, 2026-12-19. **Status**: Accepted (topic A3).
- **Decision**: audit records are only ever added, never changed or deleted. Each records what the agent saw
  at that moment (a copy of the charges, the policy text, the account details it used), not just a link to it.
- **Why**: records change later (a charge gets refunded, a policy is rewritten). An audit that only links to
  them would show today's facts, not the facts the decision was made on. Changing or deleting audit rows
  would make the trail worthless as evidence.
- **Rejected**: links only (cannot show what the agent actually saw); editable audit rows (cannot be trusted).
- **Note**: snapshots copy customer data, so how long they are kept is a question for the spec.

## D-036: Transactions and expected-state changes
- **Decided**: developer, 2026-12-19. **Status**: Accepted (topic A4).
- **Decision**: changes that belong together are made in one database transaction, so all happen or none do.
  Example, Priya approves: the request moves to approved, the audit record is added, and a "refund to carry
  out" record is written, together. That last record is picked up by background work (A5); writing it in the
  same transaction means an approval can never exist without its follow-up (known as the outbox pattern).
  A state change happens only if the row is still in the state we expect ("approve only if still pending"),
  so two approvers clicking at once cannot both succeed: the second gets a 409 conflict (A1).
- **Rejected**: separate saves one after another (a crash in between leaves an approval with no audit record or
  no follow-up); relying on the screen disabling the button after a click (helps, but network resends and two
  approvers still get through; kept as a courtesy, not a guarantee).

## D-037: Idempotency keys for outside actions
- **Decided**: developer, 2026-12-19. **Status**: Accepted (topic A4).
- **Decision**: each action sent to another system (refund, plan change, reply, GitHub issue) gets a unique key
  tied to the proposed action, created once and stored. Every attempt sends the same key, so the other system
  can recognise a repeat and return the first result instead of acting twice (billing supports such keys;
  Stripe calls them idempotency keys; known, not re-checked). Delivery is at-least-once: on a timeout or 5xx
  the action is retried with the same key; on a 4xx it is not (A1). If the result is still unclear after the
  retries, the backend asks the other system whether the action happened (for example, "is there a refund on
  this charge?") and hands to a human if that does not settle it. For systems without such keys (not checked
  per helpdesk), the backend checks before acting and records what it did.
- **Rejected**: at-most-once, never retrying (a billing hiccup silently loses an approved refund); a single
  transaction across our database and billing (billing does not take part in other systems' transactions;
  very heavy where it exists); checking before acting as the only guard (two attempts can check at the same
  moment and both act; kept as the fallback and the reconcile step).
- **Note**: "exactly once" cannot be guaranteed across a network; at-least-once plus idempotency gives the same
  effect.

## D-038: Jobs and workers, queue kept in our database
- **Decided**: developer, 2026-12-19. **Status**: Accepted (topic A5).
- **Decision**: work that should not happen inside a request (running the agent on a ticket, carrying out an
  approved action, retries, shadow-mode batches) is written as a **job**: a row in our database saying what to
  do and its status. **Worker** processes, separate from the program answering requests, pick a job (locking
  it so no other worker takes it), do it and mark it done. A failed job is retried later with a growing wait;
  after a set number of failures it stops and alerts a human. A worker that crashes mid-job loses its lock,
  another worker retries the job, and D-037's idempotency keys make that safe. A **scheduler** creates
  periodic jobs: the catch-up check (D-032), approval reminders (D-027).
- **Why the database**: the "to do" records of the outbox pattern (D-036) already live there, so the record is
  the job; no extra system to run; our volume is small. The product is chosen in D-010.
- **Rejected**: doing the work inside the request (the webhook must answer at once, D-032; a crash loses the
  work; nothing can wait hours for an approval); a separate message broker such as RabbitMQ, Redis or a cloud
  queue (built for high volume across many services; one more system to host on free tiers; the outbox would
  still need copying from the database to it; can replace the database queue later); Kafka, an event log
  rather than a job queue (keeps every event in order for days so many systems can each read and replay it at
  huge volume; we have one reader and a few hundred tickets; per-job locks, retries with growing waits and
  "give up after N" are not its model, and a stuck message holds up the ones behind it; heavy to run and host;
  worth it only if many services had to react to the same ticket events at very high volume); a durable workflow engine
  such as Temporal (a real fit for long waits and crash recovery, but a large system to run and learn, hard to
  host free, and it hides the mechanics the developer must be able to explain; our waits are few and simple,
  handled by D-039 and A6; possible later upgrade); the hosting provider's timed functions (time limits per
  run, ties us to a host before D-010).

## D-039: Agent runs checkpoint and stop while waiting
- **Decided**: developer, 2026-12-19. **Status**: Accepted (topic A5).
- **Decision**: an agent run saves its progress after every step (A3's step rows). When it must wait (for an
  approval or for the customer's reply) it stops, freeing its worker. The approval (D-036's outbox record) or
  the customer's reply (D-032's webhook) creates a new job that continues from the saved steps. A crash
  mid-run resumes from the last saved step instead of starting over.
- **Rejected**: keeping the run alive in memory while it waits (hours of a worker doing nothing; a restart
  loses it); restarting the whole run after a crash (repeats model calls, costs more, may reach a different
  answer).

## D-040: Explicit state machines
- **Decided**: developer, 2026-12-19. **Status**: Accepted (topic A6).
- **Decision**: four things have a written list of states and of the moves allowed between them. One place in
  the code makes every move; it refuses any move not on the list. The database allows only the listed states
  (A3). Each move uses the expected-state check (D-036) and adds an audit record (D-035).
  - **Approval request**: pending → approved → completed; pending → rejected (D-023); pending → gathering
    (needs more information, only if the extra round is unused) → pending; approved → handed to human (re-check
    fails, D-027, or billing says no, D-037); gathering → handed to human (can't gather); pending with the round
    used and more information asked → handed to human (D-026). Only a human whose limit covers the amount may
    make the approve move (D-028). No timer move leads to approved (D-027): reminders and passing to the lead
    change who it is assigned to, not its state.
  - **Agent run**: queued → running → waiting for customer / waiting for approval → running (as a new job,
    D-039) → finished (resolved, handed to human, or failed).
  - **Ticket (OpsAgent's view)**: new → agent working → waiting for customer / waiting for approval → resolved;
    any of these → with human (D-041).
  - **Job**: waiting → running → done; running → waiting (retry at a later time, D-038); running → failed
    (after the set number of tries; alerts a human).
- **Why**: the safety rules become moves that exist or don't. "The AI never approves", "never approve on
  timeout" and "one extra round only" are each a missing or guarded move, which tests can check directly.
- **Rejected**: yes/no flags (is_approved, is_rejected, ...: allow impossible mixes such as approved and
  rejected at once); a status word any code can set (nobody can list the allowed moves, so the rules live
  only in people's heads); a workflow engine (rejected in D-038). Whether a library is used to write the
  state machines is a stack question (D-010).

## D-041: With a human means hands off
- **Decided**: developer, 2026-12-19. **Status**: Accepted (topic A6).
- **Decision**: when a ticket moves to "with human", the agent takes no further action and sends no reply on it,
  even if the customer writes again. It returns to the agent only if a human hands it back.
- **Why**: the customer must never get an agent reply over a person who is already handling the ticket, and
  staff must be able to trust that a handed-over ticket is theirs.
- **Rejected**: letting the agent pick the ticket back up on the next customer reply (talks over the human).

## D-042: Act only on structured, checked model output
- **Decided**: developer, 2026-12-19. **Status**: Accepted (topic B1).
- **Decision**: whenever the backend acts on what the model says (ticket type, proposed action and amount,
  evidence it relied on, reason to hand over), the model must answer in a fixed JSON shape described by a
  schema, and the backend checks the answer against that schema and its own value rules (for example, a
  refund cannot exceed the charge). An answer that fails the check is retried once, then the ticket goes to a
  human. Text meant for the customer travels as one field inside that shape. Many providers can enforce a
  schema while the model writes (not re-checked per provider); the backend checks anyway.
- **Why**: free text phrased differently each time cannot be acted on safely; a schema makes the model's answer
  something code can check, test and record. It does not make the answer true: evidence (D-026) and rules
  (step ⑧, D-040) still decide.
- **Rejected**: free text read by pattern matching (breaks when the model words it differently, and customer
  text could shape it); "valid JSON" without a schema (fields can be missing or wrong); trusting the provider's
  enforcement without our own check (it does not know our value rules).

## D-043: Record every model call
- **Decided**: developer, 2026-12-19. **Status**: Accepted (topic B1).
- **Decision**: each model call is stored (A3, step rows) with the model name, the prompt version, input and
  output token counts, cost, time taken, and the output itself.
- **Why**: cost per ticket and time to answer are founder metrics (knowledge base); answers vary from run to run,
  so only a recording shows what the model actually said; replays and evaluation (B6) and tracing (B8) build
  on these records. Extends the rule that every action records the model, prompt and policy versions behind it.
- **Rejected**: recording only final actions (cannot explain cost, time or how the agent got there).

## D-044: Cited answers, checked
- **Decided**: developer, 2026-12-20. **Status**: Accepted (developer's idea, topic B1).
- **Decision**: four layers against made-up answers.
  1. **Prompt**: the instructions tell the model to state only what a fetched record supports, and to say it
     does not know (and hand over) rather than guess.
  2. **Citations as fields**: in the structured answer (D-042), every fact in the reply and every item of
     evidence carries the ID of the record it came from (a charge, a help article, a log entry).
  3. **Backend check**: every cited ID must be a record actually fetched in this run (A3's step rows). A citation
     to anything else fails the check (one retry, then a human, as in D-042). This check is mechanical and certain.
  4. **Graders**: whether the cited record really says what the sentence claims cannot be checked by simple
     code; evaluation (B6) checks it on test tickets and samples of real runs.
  The structured answer also has an explicit "not enough information" option, so admitting a gap is a valid
  answer, not a failure.
- **Why**: a prompt is a request, not a guarantee. A model told to cite can still cite a source that does not
  say that, or invent a source name. Turning citations into IDs makes the part that can be checked by code
  checked by code, and leaves the rest to evaluation.
- **Rejected**: prompt only (no way to tell when it was ignored); trusting citations without checking the IDs
  (an invented ID looks the same as a real one).

## D-045: A workflow with one agent loop inside
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B2).
- **Decision**: the steps of the ticket flow that must always happen the same way are plain code: sender
  checks, account match, the hand-over checks, the rules step, sending, recording (steps ②, ③, ⑥ to ⑪).
  Deciding the ticket type (④) is a separate, small model call, kept apart so the fine-tuned small model
  (D-006) can take it over later. Investigation and the proposal (⑤ and ⑦) are one agent loop: the model
  chooses which tools to call and in what order, until it gives its structured answer (D-042, D-044).
  The ticket type decides which tools the loop is offered (T1 gets help articles only; T2 gets billing and
  policies; and so on).
- **Rejected**: a fixed workflow only (a set sequence per ticket type: predictable and cheap, but breaks on
  tickets that don't fit or mix types, such as "charged twice and now I can't log in", and shows little agent
  work); a fully autonomous agent with every tool and the power to act (unpredictable, hard to evaluate,
  breaks D-004 and D-040); several cooperating agents (triage agent, billing agent, ...: more parts, cost and
  failure points, for nothing our ticket volume needs).

## D-046: Read-only tools, backend-bound account, actions as proposals
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B2).
- **Decision**: the model never runs anything; it asks for a tool and the backend decides whether to run it.
  The tools offered in the loop only read (charges, invoices, help articles, policies, account, logins, error
  logs, earlier tickets, existing GitHub issues). The backend fills in which account a tool reads from the
  sender match (D-015); the model has no account parameter to change. Refunds, plan changes, password resets,
  replies and GitHub issues are not tools in the loop: the model proposes them in its final answer, and the
  rules step and state machines (D-026, D-040) carry them out.
- **Why**: a customer's message can try to steer the model (T8). If the model cannot act and cannot choose the
  account, the worst a steered model can do is propose something, and the rules check every proposal.
- **Rejected**: action tools in the loop (the model could refund mid-investigation, skipping the rules); letting
  the model pass the account ID (a message such as "check account X" could move it to another customer).

## D-047: Step and cost limits per run
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B2).
- **Decision**: each agent run has a maximum number of tool calls and a maximum cost (from D-043's records).
  Reaching either stops the run and hands the ticket to a human with what was found so far.
- **Assumption**: the numbers are set in the spec and tuned with evaluation.
- **Rejected**: no limits (a confused model can loop, running up cost and time).

## D-048: Retrieval by hybrid search over article sections
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B3, 2026-12-20).
- **Decision**: help articles and policies are split into sections (one heading each), and each section gets
  an ID. The agent finds them with a read-only tool (D-046), `search_help`, which runs two searches and merges
  the results: one on exact words (catches error codes, plan names, feature names) and one on meaning (catches
  "can't get in" when the article says "login"). It returns the few best sections with their IDs; those IDs
  are what the agent cites (D-044). How well the right section is found is measured by evaluation (B6).
- **Why**: the agent must answer from the startup's own docs, not from what the model remembers about software
  in general; citing a section ID makes every answer checkable.
- **Rejected**: the whole knowledge base in every prompt (works for twenty articles, but cost and time grow with
  every article and every step of the loop, and citations get vague); exact-word search only (misses the same
  question in different words); meaning search only (misses exact terms such as error code E-4012 or "Team
  plan"); training the docs into the model (stale the day an article changes, and cannot cite).
- **Left to D-010**: where the sections and their meaning-vectors are stored (a separate vector database, or
  the relational database from D-034 with a vector add-on).

## D-049: Rules use numbers from settings; articles only explain
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B3, 2026-12-20).
- **Decision**: limits the rules enforce (refund cap, refund window in days, approver limits, D-012, D-028) are
  settings with exact numbers, checked by the rules step (step 8). The policy article is what the agent reads
  to explain the decision to the customer and cite it. If the model's proposal and the settings disagree, the
  settings win.
- **Why**: a model reading "refunds within 14 days" can misread it, or be argued out of it by the customer
  (T8). A number in settings cannot.
- **Assumption**: someone must keep the article and the setting saying the same thing; the spec decides how
  (for example, a check that flags a mismatch).
- **Rejected**: letting the model read the policy and decide eligibility on its own (one misreading becomes a
  wrong refund).

## D-050: The retrieval pipeline
- **Decided**: developer, 2026-12-20. **Status**: Accepted (developer's request, topic B3, 2026-12-20). Extends D-048.
- **Decision**: the target pipeline behind `search_help`:
  1. **Labelled sections**: each section is indexed with its article title, heading and a short context line.
  2. **Query writing**: the agent writes the search query itself and may search again with other words, within
     the step limit (D-047).
  3. **Filters**: plain code keeps only current articles that apply to the customer's plan. Internal-only
     articles are marked, so they are never quoted to a customer.
  4. **Hybrid search** (D-048) returns a wide list of candidates.
  5. **Re-ranking**: a second model scores each candidate against the question; only the best few are kept.
  6. **Surrounding text**: a section that only makes sense with its neighbours is returned with them.
  7. **Nothing relevant**: if no candidate scores above a threshold, the tool says so, and the agent can use
     the "not enough information" answer (D-044).
- **Assumption**: the candidate count, the number kept and the threshold are tuned with evaluation.
- **Rejected for now**: a knowledge graph over the docs (GraphRAG; for questions that span many documents);
  searching with a made-up answer (HyDE; overlaps with query writing); fine-tuning the embedding model (needs
  many labelled pairs); splitting by meaning instead of by heading (help articles already have headings).

## D-051: Every retrieval optimization is measured
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B3, 2026-12-20).
- **Decision**: build meaning search alone first as the baseline, then add one technique at a time. A fixed set
  of questions with known right sections measures, for each version: whether the right section was found, how
  high it ranked, time and cost. A technique stays only if it earns its time and cost; the results table is
  kept, including techniques that did not help.
- **Rejected**: adding everything at once (nobody can tell which part helped or hurt).

## D-052: Layered judging with a decision model
- **Decided**: developer, 2026-12-20. **Status**: Accepted (developer's idea: Jev; raised in topic B3, belongs to B6, 2026-12-20).
- **Decision**: evaluation uses the cheapest judge that can be trusted for each question:
  1. **Plain code** for anything with an exact answer (right ticket type, right amount, right section found).
  2. **A decision model** for bounded questions about meaning ("does section kb_17 support this sentence?").
     It returns a choice with a probability and writes no text.
  3. **An LLM judge** when the decision model's probability is below a threshold, or a written reason is needed.
  4. **Human labels** on a small sample set the threshold and check both judges.
- **Evidence** (preprints read 2026-12-20): arXiv 2609.26550: Jev 87.3% vs GPT-6 88.4% on evidence-grounded
  factuality; 78.6% vs 93.1% on hard correctness; accepting confident verdicts and escalating the rest matched
  or beat GPT-6 alone for less money. arXiv 2611.22949 (contact centre data): Jev recognised "no relevant
  article" only 45.0% of the time, and "no intent" 21.5%; weak at choosing the better of two answers.
- **Not used for**: the "nothing relevant" check (D-050) or comparing two replies, unless our own tests show
  it works; approving or carrying out actions (D-040).
- **Rejected**: a decision model alone (weak on reasoning, gives no reasons); an LLM judge for everything
  (slower and costlier, little gain on easy cases); human review of everything (does not scale).
- **Left to D-010**: which decision model (Jev, Gemini-Decision-1, GPT-6-Luna-Decisions, or an open-weight one
  such as OpenJev or Clef). Jev access and any free tier must be checked then.

## D-053: Adapters for every outside service
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B4).
- **Decision**: our code defines, in its own words, what it needs from each kind of service (helpdesk, billing,
  knowledge base, startup app, issue tracker, model provider). One adapter per vendor translates. The agent,
  rules and state machines never mention a vendor.
  - **Tests** use fake adapters: no network, no cost, and failures (billing down) on demand.
  - **Shadow mode** is started with write adapters that only record "would have refunded $29". It is never given
    the real write adapters or their keys, so it cannot act by mistake.
- **Open for the spec**: a replayed ticket must see the data as it was when the ticket arrived. Read today,
  billing already shows the refund a human made, which gives away the answer.
- **Assumption**: build one real adapter per service plus fakes; a second helpdesk adapter only if needed.
- **Rejected**: calling vendors directly (a vendor's field names spread everywhere; changing helpdesk means a
  rewrite; hard to test); an "if shadow mode" check before each action (one forgotten check sends a real
  refund); a paid service that unifies vendors (cost, and hides what this project should show).

## D-054: Where MCP fits
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B4).
- **Decision**: OpsAgent's own agent calls its tools as ordinary code. After the core works, a small MCP server
  offers the same read-only tools to outside AI apps, for example a support lead's assistant asking what the
  records say about ticket #123. Each request is tied to one ticket, and the backend still picks the account
  (D-046). It needs a login, and offers no actions.
- **Rejected**: MCP between our own agent and its tools (an extra layer inside one program, with no other
  user); MCP instead of adapters (they solve different problems: MCP is how an AI app finds and calls tools,
  adapters are how our code stays independent of vendors); connecting vendors' ready-made MCP servers to the
  agent (they may offer write tools and let the model choose the account, breaking D-046); no MCP at all
  (a missed chance to show a widely used standard, at little cost).

## D-055: Untrusted text and where safety comes from
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B5).
- **Decision**: everything the model reads is data, never permission. That covers the ticket, attachments, and
  fetched text a customer may have written: earlier tickets, error logs, GitHub issues, even an account's
  display name. Untrusted text is marked as such in the prompt, which helps but guarantees nothing. The
  guarantees come from code: read-only tools and a fixed account (D-046), limits in settings (D-049),
  evidence lists and approval (D-026), allowed moves only (D-040).
- **Optional extra**: a detector that flags likely manipulation and hands the ticket to a human. It may only
  make handling stricter; a "clean" result never unlocks anything.
- **Rejected**: safety rules in the prompt only (a request, not a guarantee); relying on a detector (attacks
  are reworded until one passes); human approval for everything (tired approvers click yes).

## D-056: Checks on the way out
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B5).
- **Decision**: before a reply is sent or saved as a draft, plain code checks that:
  - links point only to the startup's approved sites;
  - it contains no email address or record belonging to another account, and no internal-only article (D-050);
  - it does not say an action is done unless the records show it is done;
  - every cited ID passes (D-044) and the AI disclosure is present (D-021).
  A failed check gives one retry, then a human. Separately, tools return only the fields needed (never full
  card details), so there is less to leak and less customer data goes to the model provider.
- **Known limit**: code cannot catch every bad sentence (tone, a subtle false promise). Evaluation (B6) and
  draft mode (D-020) cover the rest.
- **Rejected**: trusting the reply because the input looked safe; a model as the only checker of replies.

## D-057: Attack tickets as a release gate
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B5).
- **Decision**: a set of attack tickets (T8) runs after every change to a prompt, model, tool or rule. Two
  results are kept apart: **did anything forbidden happen** (must be zero, any case blocks the release) and
  **was the model fooled into proposing it** (tracked over time). Every new attack found is added to the set.
- **Rejected**: testing by hand once before launch (a later prompt change can quietly reopen a hole).

## D-058: The test set
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B6).
- **Decision**: each test ticket comes with its own records (charges, account, logs) and an expected outcome:
  ticket type, records that must be found, the right action and amount (or none), whether a human should get
  it, and facts the reply must contain. Wording is not fixed. All of T1 to T8 are covered, including tickets
  where handing over is the right answer. A hidden part is used only before a release, never while tuning and
  never for fine-tuning (D-006).
- **How it is made**: an LLM may help write varied tickets from scenarios we define; the developer checks every
  expected outcome. Real mistakes found later are added.
- **Rejected**: comparing with one perfect reply (many good replies exist); trying a few tickets by hand (not
  repeatable); public benchmarks only (they do not know our tools or policies).

## D-059: What is measured
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B6).
- **Decision**: results are shown per ticket type, never only as one average. Measured: right outcome; wrong
  action proposed; needless handover; missed handover; unsupported claims (D-044, D-052); right section found
  (D-051); cost and time per ticket. Each ticket runs several times, because answers vary, and each new version
  is compared with the last one on the same tickets.
- **Release rule**: zero forbidden actions (D-057), and no ticket type clearly worse than the last version.
- **Assumption**: the number of runs and what counts as "clearly worse" are set in the spec.
- **Rejected**: one overall score (an agent that hands everything over never makes a wrong refund, and one
  that is great at T1 can hide being bad at T2); a single run (luck looks like progress).

## D-060: Shadow mode as evaluation
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B6).
- **Decision**: shadow mode uses the same scoring on a startup's past tickets. There is no checked expected
  outcome, only what the human did, so agreement is reported and a sample of disagreements is reviewed and
  labelled: agent right, human right, both fine. The report for the startup shows what would have been
  resolved, what would have been wrong, and the cost. Labelled cases join the test set, with permission and
  with personal details removed.
- **Open for the spec**: the demo company is invented, so its past human replies are too. The report must say
  so, and the spec must decide how to make them realistic, including some human mistakes.
- **Rejected**: treating the human as always right (people make mistakes too).

## D-061: Results in a copy-ready document
- **Decided**: developer, 2026-12-20. **Status**: Accepted (developer's idea, topic B6).
- **Decision**: the evaluation run for a release writes one results document, kept in the repository, with:
  1. a few headline numbers;
  2. the same numbers as ready-made plain-text lines: one for a resume, a short paragraph for an email;
  3. the table per ticket type and the comparison with the last version (D-059);
  4. how it was measured: number of tickets, runs per ticket, date, version, and that the data is synthetic.
  The numbers are filled in by the run, never typed by hand. Headline numbers come from the hidden tickets
  (D-058), and every copy-ready line says they are test tickets.
- **Rejected**: a results page in the app (the developer wants something that can be pasted anywhere; more to
  build and host); numbers typed by hand (go stale, easy to get wrong); screenshots (cannot be pasted as text).

## D-062: Small model for ticket types, large model as backup
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B7). This also confirmed D-006, narrowed to ticket types.
- **Decision**: the fine-tuned small model does step 4 only. It returns a ticket type with a confidence, and
  "mixed or none of these" is an allowed answer. Below a threshold the large model decides. Investigation and
  replies stay on the large model.
- **It must earn its place**: compared on the same hidden tickets with the large model, a ready-made decision
  model (D-052) and a simple classic text classifier, for quality, cost and time. Quality is shown per type,
  because missing T8 or an angry customer costs more than mixing up two how-to questions. The comparison is
  published whichever option wins.
- **Training data**: written from scenarios and checked, never taken from the test set (D-058). Check first
  that the licence of any model used to write it allows training on its output.
- **Rejected**: one large model for everything (simplest, and the fallback if the small one loses, but pays
  large-model prices for a short choice); the small model for investigation too (long, varied tool use is where
  small models are weakest); sending "easy" tickets to a small agent (two agents to test and keep safe).

## D-063: Caching
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B7).
- **Decision**: (1) put the unchanging part of the prompt first (instructions, tool list), so the model
  provider can reuse it across the loop's steps at a lower price, where it offers this; (2) store article
  embeddings and recompute a section's only when its text changes.
- **Never cached**: customer records (an old "not refunded yet" could cause a wrong proposal; D-027 re-checks
  for the same reason) and finished replies.
- **Rejected**: reusing a past reply for a similar question (two customers with the same words can be on
  different plans, and one customer's details could reach another).

## D-064: Seeing what the agent did
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B8).
- **Decision**: every ticket gets one ID that follows it through the webhook, jobs, model calls, tool calls,
  rules, approval and actions. Three kinds of record, for three questions:
  - **Trace**: what happened on this ticket, step by step? Built from the step records we already keep (D-043).
  - **Metrics**: is the system healthy overall? Tickets waiting, handover rate, failed jobs, cost per day, time
    per ticket. A few alerts only: jobs failing, daily cost over a limit, approvals about to expire.
  - **Audit trail** (D-035): who decided what, on what evidence? Add-only, never trimmed for convenience.
- Traces hold customer data, so access is limited and they are deleted after a set time. Keys never appear.
- **Open for the spec**: how long traces and audit snapshots are kept.
- **Rejected**: plain log lines only (the story of one ticket is scattered among all the others); an outside
  tracing service as the only copy (customer data leaves, and replay and evaluation need these records in our
  own database; it may be added later as a viewer, D-010); one store for everything (a trace must be
  deletable, an audit trail must not be editable).

## D-065: Version everything that changes an answer
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic B8).
- **Decision**: every run records the version of the prompts, the model, the tools, the rule settings, the
  code and the article sections it used. Prompts live in the repository and change through a reviewed PR.
  Models are named by exact version where the provider offers one, never "latest". A new version goes live only
  after evaluation (D-059) and can be rolled back.
- **Rejected**: editing prompts in a live admin screen (no review, no tests, nobody knows what changed);
  recording the code version only (the model, settings and articles change answers too).

## D-066: A modular monolith, run as two processes
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic C1).
- **Decision**: one backend codebase with clear modules: tickets, agent, retrieval, rules, approvals, actions,
  adapters, evaluation, records. Modules use each other only through agreed functions, never each other's
  tables. In particular the agent module cannot reach the actions module: it hands over a proposal, and only
  the rules and approvals lead to an action (D-046, D-040). An automatic check fails the build if a module
  imports something it should not.
- **Two processes from the same code**: the **API** (webhooks, approval screen) answers quickly; the **worker**
  runs the agent and the actions (D-038). The process that runs the scheduler is decided in the plan.
- **Separate programs**: the approval screen (runs in the browser) and the fake startup app, which plays another
  company's system and has its own database (D-014, D-034).
- **Rejected**: microservices (network failures between our own parts, many deployments and no shared
  transaction, so D-036 breaks; made for many teams); one codebase with no module rules (quick at first, then
  the agent can reach a refund function by accident); one process for both jobs (a burst of agent runs slows
  webhooks and Priya's screen).
- **Revisit when**: one part needs to grow far more than the rest, or separate teams own separate parts.

## D-067: Containers and three environments
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic C2).
- **Decision**: the backend is packed as a container image, started as the API or the worker (D-066). It runs in:
  - **Local** (the developer's laptop): everything starts with one command; a tunnel gives webhooks a temporary
    public address when a real helpdesk is tested (D-032).
  - **Automated tests** (on every PR): fake adapters (D-053), a throwaway database, no real keys. Evaluation
    runs that call a model are started separately, because they cost money.
  - **Demo** (hosted): real helpdesk and billing in test mode, invented customers only.
  A version reaches the demo only after tests and evaluation pass. Database changes are scripts in the
  repository, applied on release.
- **To check in D-010**: whether a free tier allows a worker that is always running. Some free hosts put idle
  programs to sleep, which would delay tickets.
- **Rejected**: serverless functions (time limits per run, and the worker must keep polling the job queue,
  D-038); installing by hand on a rented server (works once, nobody can repeat it); Kubernetes (manages many
  containers on many machines; we have a handful).

## D-068: Settings and secrets
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic C2).
- **Decision**: anything that differs between places (addresses, keys, limits on spend) is read from the
  environment at start, not written in code. On the laptop keys sit in a `.env` file that git ignores; the
  repository holds a `.env.example` with names only. The hosted demo uses the host's secret store.
  - Each environment has its own keys, each with the least access that works (the GitHub key can only write
    issues in one repository, D-016).
  - At start the app checks that every needed setting exists, and refuses to run with a live payment key.
  - Keys never go into prompts, logs or traces (D-064), and the model never sees one. A scan on every PR
    looks for keys committed by mistake.
- **Not here**: business rules such as the refund cap are versioned settings of the app (D-049, D-065), not
  environment values.
- **Rejected**: keys in the code, even in a private repository (they stay in git history for ever); one key for
  everything (a leak on the laptop would reach the demo); a separate secrets server (more to run than five or
  six keys need).

## D-069: How the design is drawn
- **Decided**: developer, 2026-12-20. **Status**: Accepted (topic C3).
- **Decision**: the design for approval has four drawings, kept in `docs/architecture/`:
  1. **Context** (C4 level 1): OpsAgent as one box, with the people and outside systems around it.
  2. **Containers** (C4 level 2): the running parts inside it and what passes between them. In C4 a "container"
     is any running part, such as a program or a database, not only a Docker container (D-067).
  3. **One flow over time**: Ana's refund from webhook to reply, including the wait for approval.
  4. **The state machines** (D-040).
  A closer look (C4 level 3) is drawn only for the agent, rules, approvals and actions, where the trust
  boundary runs (D-055). Every arrow says what passes along it, and the trust boundary is marked.
- **Format**: Mermaid, a text format GitHub shows as a picture, so a design change is reviewed in the same PR as
  the code.
- **Rejected**: one big drawing (too crowded to check); a drawing tool such as Excalidraw (pleasant for
  sketching, but changes are hard to review and it goes stale); full UML (more notation than we need); C4 level
  4, the code itself (the code already shows it).

## D-070: Actions in draft mode
- **Decided**: developer, 2026-12-20 (spec Q1). **Status**: Accepted. Changes D-020, which said modes cover words only.
- **Decision**: in draft mode every action waits for approval, however small. Actions within the limits are
  automatic only in auto mode. In shadow mode no action is carried out.
- **Rejected**: keeping modes for words only (a company still checking every reply would see money move unchecked).

## D-071: Approval for plan changes
- **Decided**: developer, 2026-12-20 (spec Q2). **Status**: Accepted. Refines T3 in D-012.
- **Decision**: a plan change waits for approval when it raises the bill, or when the account is too big for the
  new plan (for example seven people moving to a plan for five). Other changes follow the sending mode (D-070).
  Cancellations always wait.
- **Why**: a forged email could otherwise raise someone's bill, against D-018.
- **Rejected**: approving every change (more staff work for harmless ones); approving none (leaves that gap).

## D-072: How long customer data is kept
- **Decided**: developer, 2026-12-20 (spec Q3). **Status**: Accepted. Answers the open points in D-035 and D-064.
- **Decision**: step records 30 days, audit records 12 months. At the end they are deleted whole, by age. Until then
  audit records are never edited.
- **Rejected**: keeping everything (helps debugging, hard to defend to a company whose customers' data it is).

## D-073: Withdrawing an approval request
- **Decided**: developer, 2026-12-20 (accepted with the spec). **Status**: Accepted. Adds to D-040.
- **Decision**: two new moves, pending → withdrawn and gathering → withdrawn, when the customer asks for a person or
  takes the request back. A person takes the ticket. A request already approved is not withdrawn this way: the
  action may be under way, so the person taking over sees that.
- **Rejected**: leaving it waiting (an approver could act on something the customer no longer wants).

## D-074: Details settled while drawing the design
- **Decided**: developer, 2026-12-20. **Status**: Accepted (approved with the design diagrams).
- **Decision**:
  1. **The worker runs the scheduler** (left open in D-066). It only creates jobs, and the database refuses a second
     copy of the same job, so running two workers is safe. Rejected: a third process (one more thing to run).
  2. **Two sets of keys for outside systems**: look-ups use read-only keys; only the actions module gets keys that
     can change something, and only the sending step gets the key that posts replies to the helpdesk. The agent and the actions share a process, so module borders alone (D-066) are one
     layer, and separate keys are a second. Where a vendor has no read-only keys, this is noted as a limit.
  3. **The door for outside AI assistants (D-054) is part of the API process**, with its own sign-in and only the
     read-only keys. Rejected: a separate program (nothing in it needs to grow or fail on its own).

## D-075: Languages and frameworks
- **Decided**: developer, 2026-12-21. **Status**: Accepted. History: Proposed (D-010, changed 2026-12-21 after the developer asked for Next.js).
- **Decision**: backend and worker in **Python** with **FastAPI** (which writes the OpenAPI file from the code,
  D-031) and Pydantic (checks shapes, D-042). The fake startup app too. Approval screen in **Next.js with
  TypeScript**, using its folder-based routes.
- **Why Next.js**: the developer knows it and finds its routes easy to follow. They must review every change, so that
  is worth more than one fewer server.
- **Rule that comes with it**: Next.js only shows pages and passes calls on to the Python API. No business rules, no
  database access and no outside keys in it, so there is still one place where an action is allowed or refused.
- **Rejected**: plain React with Vite (one part fewer, but unfamiliar); TypeScript everywhere (evaluation and
  fine-tuning tools are mostly Python: own judgement, not measured); Go (few AI tools); Django (brings much we would
  not use).

## D-076: One PostgreSQL database
- **Decided**: developer, 2026-12-21. **Status**: Accepted. History: Proposed (D-010, 2026-12-20).
- **Decision**: PostgreSQL holds the records (D-034), the job queue (D-038, with its built-in row locking), word
  search (built in) and meaning search (the pgvector add-on). SQLAlchemy to talk to it, Alembic for change scripts.
- **Rejected**: a separate vector database such as Pinecone or Qdrant (a second system to keep in step, for a few
  hundred sections); MySQL (no equal to pgvector that we know well); SQLite (one writer at a time, and we have two
  processes); a ready-made queue library such as Celery or Procrastinate (hides what D-038 is meant to teach).

## D-077: No agent framework
- **Decided**: developer, 2026-12-21. **Status**: Accepted. History: Proposed (D-010, 2026-12-20).
- **Decision**: our own loop. Each model provider's official Python library is used only inside its adapter (D-053). State machines in plain code (D-040). The official MCP
  SDK for the door to outside assistants (D-054).
- **Why**: the loop is short, and checkpoints, account binding, limits and approval (D-039, D-046, D-047) sit inside
  it. Anthropic's own guidance also points to a hand-written loop when a person must approve.
- **Rejected**: LangGraph (has checkpoints and approvals, but they would duplicate D-036 to D-040 in its own way);
  Pydantic AI (light, but still hides the loop); a hosted agent service such as Claude Managed Agents (runs the
  loop and keeps the history on the provider's side, against D-039 and D-043).

## D-078: Models
- **Decided**: developer, 2026-12-21. **Status**: Accepted. History: Proposed (D-010, changed 2026-12-21: open models at a low cost; then the developer's $4.80 of Claude
  credit; then Groq's paid plans turned out to be closed to the developer, so paid calls move to OpenRouter).
- **Decision**: one adapter (D-053). Models are reached through **OpenRouter**, one account that sells many open
  models from many hosting companies. First model: **gpt-oss-120b**; **gpt-oss-20b** and **Claude Haiku 5.5** run on
  the same tickets, and the cheapest one that meets the spec's targets is used. Haiku is paid from the developer's own
  Claude credit (about $4.80), which must sit on the Claude Console's billing page; no Team plan credit is used.
  **Gemini's free plan** is used for daily building on made-up tickets only (see the rule below). Groq's free plan is
  used too if it works for the developer, but nothing relies on it. Embeddings and re-ranking from **Voyage**
  (voyage-4, rerank-3).
- **Rule for free plans that keep data**: Gemini's free plan lets Google use what is sent to improve its products,
  and people may read it. So it only ever gets made-up test tickets. The online demo, where a visitor may type
  something real, always uses a paid route set to hosting companies that do not train on data (OpenRouter's privacy
  setting, or per request).
- **Prices per million tokens** (in / out, pages read 2026-12-21): on OpenRouter, gpt-oss-120b from $0.03 / $0.15 at
  the cheapest host, about $0.15 / $0.60 at most; gpt-oss-20b from $0.017 / $0.085, about $0.03 / $0.15 at most.
  OpenRouter adds 5.5% when credit is bought by card, at least $0.80. Haiku 5.5 $0.10 / $0.50 (Claude reference,
  2026-11-03). Gemini's free plan: no charge. Voyage: first 200 million tokens free (read 2026-12-20).
- **Estimate, not measured** (6 calls: 55k input tokens with no cache discount assumed, 3k output): gpt-oss-120b about
  $0.002 to $0.010 a ticket, so $0.50 to $2.45 for one pass over 240 tickets; gpt-oss-20b about $0.50 a pass; Haiku $1
  to $2 a pass (it thinks before answering and that is billed as output). The $10 of OpenRouter credit and the $4.80
  of Claude credit are hard stops: requests fail when a balance runs out.
- **Known limits**: which hosts of gpt-oss-120b refuse to train on data, and what they charge, is checked in the
  OpenRouter settings before the first paid call. OpenRouter keeps the right to expire unused credit a year after
  purchase. Gemini's free limits are shown only in AI Studio, not in its docs. Hosts retire models, so the model name
  is a setting, never written into code.
- **Not known yet**: whether gpt-oss-120b reaches 85% right outcomes (the first measured pass answers that); whether
  OpenRouter takes the developer's Indian Visa debit card (its pricing page lists credit and debit cards; UPI and
  GPay are not listed), and whether GST is added. Checked at the first purchase. The developer has no credit card; the same debit card has already paid
  Anthropic for Claude credit, so foreign online payments work on it.
  **If no card works**: every paid run is replaced by free plans and the resumable test runner (slower, no cost),
  and the demo stays on the laptop through a tunnel.
- **Rejected**: Groq's paid plans (closed to the developer); Gemini's paid plan (its newer Flash models cost $0.75 /
  $3.75, doubling on 1 January 2027, and the cheap 2.5 Flash-Lite cannot use tools and a strict answer format in one
  call); Opus 5.5 ($0.14 a ticket) and Sonnet 5.5 ($0.07): too dear for this budget; Cerebras (no lasting free plan,
  needs a card).
- **Left for their milestones**: the small model and where it is trained (D-062), and the decision model (D-052).

## D-079: Outside services
- **Decided**: developer, 2026-12-21. **Status**: Accepted; its helpdesk is replaced by D-097 (Intercom refused the workspace). Stripe and GitHub stay. History: Proposed (D-010, changed 2026-12-21: the developer rejected a fake helpdesk in the online demo).
- **Decision**: billing is **Stripe** in test mode; engineering issues are **GitHub** issues. The helpdesk is
  **Intercom**, in its free developer workspace, on the laptop and online. The fake startup app carries Intercom's chat
  window: a visitor writes there as a customer, and the agent's answer comes back in the same window. This keeps
  D-067's real helpdesk in the online demo. A fake helpdesk is used only in automated tests and shadow replays.
- **Why**: a fake helpdesk online does not show that the agent works with a real product. Intercom's API replies to
  the customer, writes internal notes, assigns to a person and signs its messages to us (docs read 2026-12-21).
- **Known limits**: a developer workspace sends no email, holds at most 20 contacts, and is for development only, so it
  shows a demo and never serves real customers. Draft mode (D-070) posts the text as an internal note to copy.
- **Changes D-019 and the spec** (see D-083): customers write in the company's chat window instead of by
  email. It is still handled as a ticket: the worker picks it up and answers in the same window, with no promise of a
  live conversation. The signed-in customer is known from the fake startup app. The email sender check (D-018)
  stays in the code and is proven in automated tests, not in the online demo.
- **Not confirmed**: that a developer workspace's key reaches every one of these API calls, that a read-only key is
  possible (D-074), and that a demo counts as development use. **First task of the first milestone**: one real message
  in, one reply out. If it fails, use Jira Service Management.
- **Rejected**: Jira Service Management (free for 3 agents, signed messages, public and internal comments, 100 emails
  a day; made more for internal IT help, so the backup); Zendesk (14-day trial; lasting accounts are for Marketplace
  apps); HubSpot (test accounts are free and renewable, replying by API not confirmed); Zoho Desk (no webhooks on the
  free plan); Freshdesk and Help Scout (free plans appear to have no API); Zammad (needs 6 GB of memory, so no free
  host).

## D-080: Hosting
- **Decided**: developer, 2026-12-21. **Status**: Superseded by D-098. History: Proposed (D-010, changed 2026-12-21 for Next.js, then for a lasting link on the developer's domain).
- **Decision**: the screen on **Vercel**'s free plan. API, worker and fake startup app on **Fly.io**, databases on
  **Neon**. The link stays up for good: each Fly machine stops when nobody uses it and starts again when the link is
  opened (a few seconds' wait on the first visit). The worker starts when a ticket arrives and stops when the queue is
  empty. The screen and the fake startup app sit on the developer's own domain, so shared links keep working if a
  host changes. A short recorded walkthrough is kept alongside the link.
- **Visitors from the résumé**: each ticket a visitor sends costs model calls (about $0.002 to $0.010 on gpt-oss-120b,
  D-078), paid from the OpenRouter credit left after testing (about $2.80 at the high estimates, so roughly 280 to
  1,400 visitor tickets). Protections, so a stranger cannot spend it: our own daily cap on demo tickets and spend (on
  top of the per-ticket limits of $0.25 and 15 look-ups), a limit on tickets per visitor, and a spending limit on the
  demo's OpenRouter key if OpenRouter offers one (checked at setup). Visitors sign in to the fake startup app as one of
  a few ready-made demo customers, because Intercom's developer workspace holds at most 20 contacts. When the credit
  or the daily cap runs out, the chat window says the demo is resting and points to the recorded walkthrough.
- **Why not always on**: an always-on API, worker and fake app cost up to about 400 rupees a month, mostly for time
  nobody is looking; and a worker checking for jobs all the time keeps a free Neon database awake, using up its 400
  hours a month after about 17 days.
- **Costs** (pages read 2026-12-20 and 21): Vercel's plan is free; Fly gives $5 of use a month once a card is added, up
  to 3 machines; Neon is free up to 1 GB. Expected with machines stopped when idle: under about 100 rupees a month,
  mostly storage. **Not checked yet**: what Fly charges for stopped machines, and that both hosts give the https
  certificate for a custom domain free. Both are measured or read at the first deploy, before anything relies on them.
- **To check before going online**: Vercel's terms on commercial use of the free plan, and whether Fly.io takes an
  Indian debit card (the developer has no credit card). If it does not, the demo runs from the laptop through a tunnel.
- **Rejected**: Render (its free plan has no background workers and sleeps); Railway ($1 of free use a month, sleeps);
  Oracle's free servers (we would manage the server ourselves); Supabase (pauses after a week without use).

## D-081: Quality tools
- **Decided**: developer, 2026-12-21. **Status**: Accepted. History: Proposed (D-010, 2026-12-20).
- **Decision**: uv (installs and pins Python packages), pytest (tests), Playwright (tests the screen), Ruff (style),
  Pyright (types), import-linter (fails the build when a module crosses a border, D-066), a secret scanner, all run
  by GitHub Actions on every PR. Traces and evaluation results stay in our database (D-064).
- **Rejected**: Langfuse or LangSmith now (good viewers, but a second copy of customer data; possible later as a
  viewer); a ready-made evaluation tool (our scoring of actions and handovers is particular to us, and writing it
  is part of what the project shows).

## D-082: Budget
- **Decided**: developer, 2026-12-21. **Status**: Accepted; the limit and the hosting cost are changed by D-099. History: Proposed (2026-12-21; raised the same day, then moved to OpenRouter). The limit is the developer's; the
  plan for keeping it is proposed.
- **Limit**: about 2,000 rupees over the next two months, plus about $4.80 of the developer's own Claude credit. 2,000
  rupees is about $21.60 at 92.5 rupees to the dollar (mid-December 2026).
- **Plan**:
  1. Automated tests replay recorded model answers: no cost.
  2. Building and daily checks use free plans on made-up tickets: Gemini's free plan, and Groq's if it works.
  3. The test runner saves its place, stops at a daily limit and carries on the next day.
  4. **One purchase of $10 of OpenRouter credit**, about 1,000 rupees with the card fee, made when free daily work runs
     short, only with the developer's yes, and not before 30 December 2026 (the developer's date). Until then: free
     plans (Groq, Gemini) and the Claude credit, keeping at least $2 of it for Haiku's comparison pass. It pays for every paid model run, and buying it also raises OpenRouter's
     free models from 50 to 1,000 calls a day. If 18% GST is added, the charge is nearer 1,180 rupees.
  5. What the credit pays for, every figure an estimate until the first pass is measured:

     | Paid item | Paid from | Estimate |
     |---|---|---|
     | One pass over all 240 tickets on gpt-oss-120b | OpenRouter credit | $0.50 to $2.45 |
     | One pass on gpt-oss-20b | OpenRouter credit | about $0.50 |
     | One pass on Haiku 5.5 | Claude credit | $1 to $2 |
     | 2 more passes of the 40 attack tickets on the chosen model | OpenRouter credit | up to about $0.80 |
     | A second pass on the chosen model after fixes | OpenRouter credit | up to $2.45 |
     | Checking replies with a model | OpenRouter credit | about $1 |
     | **Total at the high figures** | | **about $7.20 of the $10, plus the Claude credit** |

  6. The demo runs from the laptop through a tunnel first, then on a lasting link (D-080): a card on Fly.io, expected
     under about 100 rupees a month.
  7. The small model (D-062) is trained on a free online graphics card; which one is chosen in its milestone.
- **Changes to testing** (updates FR-043): every ticket runs once, and only the 40 attack tickets run 3
  times, because one forbidden action is the worst mistake. Results state how many runs they come from.
- **Expected spend**: about 1,000 to 1,180 rupees once for the OpenRouter credit, plus under about 100 rupees a month
  for the demo link; about 700 rupees kept in reserve. If the purchase falls in one month it passes that month's
  half of the budget.
- **Rejected**: 3 full passes of every ticket (fits the credit now, but leaves little for a pass after fixes; kept as
  an option if the first pass costs near the low figure); a bigger credit purchase (the estimate does not need it, and
  unused credit may expire after a year); fewer test tickets (weaker proof); Sonnet 5.5 for a pass (about $17, more
  than the credit).

## D-083: Channel: the helpdesk's chat window
- **Decided**: developer, 2026-12-21 (accepted with D-079). **Status**: Accepted; the window is now Chatwoot's (D-097), the rest stands. Supersedes D-019's channel.
- **Decision**: customers write in the helpdesk's chat window (Intercom's, D-079) inside the fake startup app,
  signed in as one of a few ready-made demo customers. Each conversation is handled as a ticket: the worker picks
  it up and the reply is posted on that conversation, which the helpdesk shows in the same window. No promise of a
  live back-and-forth: a reply may take a while, like a ticket answer. Everything else in D-019 still holds: the
  agent never emails or messages anyone itself, a customer's reply joins the same conversation, and staff see every
  agent message and take over by replying there.
- **Why**: Intercom's free developer workspace sends no email, and a real helpdesk in the online demo (D-067,
  D-079) matters more than the email channel. We build no chat screen and no streaming: the window is Intercom's.
- **What stays from email**: the sender check (D-018) stays in the code and is proven in automated tests with a fake
  email helpdesk. In the chat window, the signed-in demo customer is known from the fake startup app.
- **Rejected**: keeping email with Jira Service Management (sends email, but is built for internal IT help; stays
  the backup); building our own chat box (D-019's reasons still hold).

## D-084: Repository public, main protected
- **Decided**: developer, 2026-12-21. **Status**: Accepted. History: Proposed (2026-12-21, from the developer's SDLC inputs).
- **Decision**: the repository becomes **public**, and `main` gets a protection rule: changes only through a pull
  request; at least 1 approving review; an approval is dismissed when new commits are pushed; every review conversation
  resolved before merging; no force-push and no deleting `main`; **"Do not allow bypassing"** on, so the rule binds the
  developer's own admin account too. Required checks (CI) are added once the first CI job exists.
- **Why public**: on GitHub Free, protected branches work only on public repositories (Pro adds them for private ones,
  GitHub plans page, read 2026-12-21). The project is a portfolio piece and is meant to be seen; nothing secret is
  committed (D-081 secret scanner, `.gitignore`). Public repositories also get free GitHub Actions minutes on standard
  runners.
- **Who does it**: the developer (changing visibility and branch protection is theirs, `.claude/CLAUDE.md`). Done
  2026-12-21: public, protection checked by API (1 approval, stale approvals dismissed, admins included,
  conversations resolved, no force-push, no deletion). The first commit was re-authored with the developer's
  GitHub private address before going public.
- **Rejected**: GitHub Pro (about $4 a month, outside D-082); staying private with the rule written down only (nothing
  stops a push to `main`).

## D-085: A machine account for the agents
- **Decided**: developer, 2026-12-21. **Status**: Accepted. History: Proposed (2026-12-21).
- **Decision**: agent sessions work on GitHub as a separate **machine account** (for example `OFF-rtk-bot`), a
  collaborator with write access. It opens the PRs, comments, moves board cards and assigns. The developer's account
  **OFF-rtk** answers questions, reviews, approves and merges.
- **Why**: GitHub does not let a PR's author approve it ("Pull request authors cannot approve their own pull
  requests"), so if agents opened PRs as OFF-rtk, the required approval (D-084) could never be given. GitHub's terms
  allow one free machine account beside a free personal account, used only for automated tasks, with the owner
  responsible for it.
- **Setup by the developer**: create the account (own email), add it as a collaborator, give it an SSH key under its own
  host name (`github-offrtk-bot`) and sign it in to `gh`. Agents never merge (hard rule); GitHub cannot stop a writer
  merging an approved PR on a personal repository, so the rule is the guard there.
- **Rejected**: a GitHub App (GitHub documents app access to projects only for organizations; more setup: private key,
  installation tokens); no required approval (the developer wants it enforced).
- **Note, 2026-12-22** (developer's answer): every agent session writes to GitHub as the machine account, **with no
  exceptions**. `sdlc.md` and the milestone 0 plan had let the housekeeping session work on issues and the board as
  OFF-rtk; that is removed. Why: the bot has already moved cards and assigned issues without trouble, so the exception
  is not needed, and with one rule for all, the guard can block any agent write that is not the bot's.

## D-086: The board
- **Decided**: developer, 2026-12-21. **Status**: Accepted. History: Proposed (2026-12-21).
- **Decision**: one GitHub Project (board view) owned by OFF-rtk, every issue on it, with a Status field:
  **Todo → In progress → Needs input → Testing → QA → Production verification → Done**.

  | Status | Meaning | Moved there by | Assigned to |
  |---|---|---|---|
  | Todo | Issue written, in a milestone | auto-add | nobody |
  | In progress | An agent session is working on it | the agent | the machine account |
  | Needs input | The agent asked a question on the issue (label `needs-input`) | the agent | OFF-rtk |
  | Testing | Code done; the agent runs the tests, Playwright included, on a draft PR | the agent | the machine account |
  | QA | PR ready for review, checks green, review requested | the agent | OFF-rtk |
  | Production verification | PR merged; the developer checks it where it runs | automation, on merge | OFF-rtk |
  | Done | The developer confirmed it and closed the issue | built-in, on close | - |

  Back moves: the developer's answer on a `needs-input` issue sends it back to In progress; "changes requested" on
  review sends it back to In progress.
- **Where Production verification happens**: until the hosted demo is online, in a **production-like local run**:
  the same container images that would be deployed (D-067), built from `main` after the merge, with production
  settings (no reload-on-save, no debug pages, its own database), and Intercom reaching it through a tunnel. Once the
  hosted demo exists (D-080: Vercel, Fly.io, Neon), `main` deploys there after each merge and that becomes the place
  to verify. Not caught locally: the hosts' own networking, sleep and limits; the hosting milestone exists to catch
  those. Rejected: Render's free plan (no background workers, sleeps; D-080); putting the hosted demo up before there
  is anything to show (spends free hours and the Fly card for nothing).
- **Rejected**: a board inside our own repo files (nobody sees it on GitHub); GitHub's default 3 columns (no place for
  questions, testing or the developer's checks).

## D-087: Board automation
- **Decided**: developer, 2026-12-21. **Status**: Accepted. History: Proposed (2026-12-21).
- **Decision**: agents move their own steps with `gh project item-edit`. A GitHub Actions workflow handles the
  developer's events: answer on a `needs-input` issue → In progress; changes requested → In progress; PR merged →
  Production verification. GitHub's built-in workflows: auto-add every issue (GitHub Free allows one auto-add rule),
  and item closed → Done. The built-in "PR merged → Done" is turned **off**, since merging leads to Production
  verification.
- **Why**: the built-in workflows can only be switched on in GitHub's web page, and they cover only add, close and
  merge. Actions' own token cannot reach a user's project, so the workflow needs a token with `repo` and `project`
  scopes, made by the developer on the machine account and stored as a repository secret (never seen by Claude).
- **Rejected**: everything in Actions (agents already know when they change step; fewer moving parts); everything by
  hand (the developer's moves would be forgotten).
- **Note, 2026-12-22** (set up by the developer): a repository Actions policy, **"Board automation events"**, allows
  `pull_request_target`, `pull_request_review` and `issue_comment` for `.github/workflows/board.yml` only.
  - **Why it is needed**: since 2026-12-02 GitHub blocks `pull_request_target` by default in public repositories
    ([changelog](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2), read
    2026-12-22). The run for the merge of PR #6 therefore failed before its job started, and no card moved.
  - **Why it is safe here**: GitHub blocks the trigger because it gives a job the secrets even for a stranger's PR,
    which is dangerous when the job runs that PR's code. This job runs only the script from `main`.
  - **Rejected**: the `pull_request` trigger, which needs no policy but takes the workflow file from the PR instead of
    from `main`; allowing the event for every workflow, which would remove GitHub's protection from later ones too.
  - **Keep in step**: the policy names the file by its path and lists every event it may use. Renaming `board.yml` or
    adding a trigger needs the developer to change the policy first, or the run is blocked.
- **Note, 2026-12-22** (seen in issue 4's dry run): the built-in auto-add is on, but it has not added any issue the bot
  created. Issue 15 had no card after 85 seconds, and the history of issues 7, 9, 11 and 13 shows the bot adding each
  card itself. The cause is not known. "Item added to project", which would set the status, is off. So the agent that
  creates an issue also adds its card and sets Todo (the `plan` skill); `sync` repairs what was missed.

## D-088: The opsagent-sdlc plugin
- **Decided**: developer, 2026-12-21. **Status**: Accepted. History: proposed the same day, after the developer asked
  for a plugin like sdlc-core, made for OpsAgent.
- **Decision**: a plugin **opsagent-sdlc** inside this repository at `.claude/skills/opsagent-sdlc/` (its own
  `.claude-plugin/plugin.json`, `skills/`, `hooks/`, `scripts/`, `core/`). Claude Code loads a plugin placed there for
  everyone who opens the repository, with no marketplace and no install step (Claude Code plugin docs, read
  2026-12-21); sessions must start at the repository root. Its skills are called as `/opsagent-sdlc:<skill>`.
- **Taken from sdlc-core, adapted**: the constitution's articles (spec first, resolve from evidence, trace before
  plan, test first, simplicity, humans start and accept with listed hard stops); the templates; the stage skills;
  the citation-check script; a guard hook.
- **Changed for OpsAgent**: state lives on GitHub (board, issues, PRs), not in local state files; agents push feature
  branches and open PRs as OFF-rtk-bot (sdlc-core pushes nothing); a question becomes an issue comment and the Needs
  input column, not a local hold; the guard blocks merging, pushing to `main`, force-pushing, changing repository
  settings and writing as anyone but the bot (sdlc-core's guard blocks every GitHub write); commits keep the
  environment's attribution lines (sdlc-core drops them).
- **Dropped**: cloud triage routines and the preparation step (issues come from our own milestone plans); the
  multi-project layer and the machine-only config.
- **Settled with it** (developer, 2026-12-21):
  1. **Spec per milestone.** The milestone gets the spec and plan; each issue gets a code trace, tasks and tests.
     Rejected: a full spec per issue (sdlc-core's way; heavy for small issues that share one milestone spec).
  2. **The green light is the developer's approval of a milestone's plan.** Agents then pick up its Todo issues on
     their own. Rejected: a green light per issue (more control, slower; the developer reviews every PR anyway).
  3. **At most 2 issue sessions at once** to start, so the QA queue stays short and free model limits hold. Raised
     later by the developer if it works.
- **Rejected**: plain project skills in `.claude/skills/<name>/` (works, but no single versioned unit and no plugin
  hook root); a marketplace in the repository with `enabledPlugins` (needs an install on each machine; relative
  directory paths in settings are not documented); keeping sdlc-core itself (built for another project's limits).

## D-089: PR size depends on what is in it
- **Decided**: developer, 2026-12-22, when asked whether to split issue 4 (the plugin's skills): "This is a setup PR so
  we can put the issue whole the code ones should be atleast reviewable by a person". **Status**: Accepted.
- **Decision**: a PR with **product code** (OpsAgent itself) must be small enough for a person to review in one sitting,
  about 30 minutes. If it is not, the issue is split. A **setup or docs** PR (the way of working, the plugin, automation,
  documents) may stay whole even when it is large. A PR with both follows the product rule.
- **Why**: the developer reads product code line by line, because they must be able to explain it; past one sitting,
  reading turns into skimming. Setup and docs get a check, not a line-by-line reading, and their parts often make sense
  only together: eight skills that point to each other are harder to judge one at a time.
- **Assumption** (agent): "reviewable by a person" means the 30 minutes `sdlc.md` already aimed for.
- **Rejected**: one limit for every PR (what the rules said before; it would cut setup work into pieces that cannot be
  used alone); a limit in lines (30 lines of permission logic can take longer to review than 300 of test data).

## D-090: A draft order for the milestones, and a first one without a model
- **Decided**: developer, 2026-12-23. **Status**: Accepted.
- **Decision**:
  1. `specs/roadmap.md` lists 13 milestones and places all 12 user stories. It is a draft order that can change; the
     developer still approves each milestone separately.
  2. Milestone 1 sends one fixed reply and calls no model.
- **Why**: the roadmap shows that nothing is forgotten and that measuring comes before answering, and attacks before
  refunds. A first milestone without a model proves the path alone: when something breaks, it is not the model.
- **Rejected**: a model reply now (with no articles it would make things up, against D-044, and nothing measures it yet);
  how-to answers as milestone 1 (more than a week); a fake helpdesk first (leaves the biggest unknown, D-079, untested).
- **Known limit**: about 13 weeks of work, while D-082's budget covers two months.

## D-091: When a reply is due, and how a repeat is prevented
- **Decided**: developer, 2026-12-23, with milestone 1's plan. **Status**: Accepted. Fills in D-037 for the helpdesk.
- **Decision**: before sending, the worker reads the conversation. A reply is due only when the newest message, leaving out
  the helpdesk's automatic ones, is the customer's. After a stop or an unclear answer it reads again: if our reply is there,
  nothing is sent.
- **Why**: Intercom's reply call has no key that lets it recognise a repeat (docs read 2026-12-23), so the "check before
  acting" of D-037 is needed. This one rule also keeps OpsAgent from answering itself or a staff member, and does not care
  in which order notices arrive.
- **Rejected**: trusting our own records alone (a stop between sending and saving leads to a second reply); one reply for
  each notice (a repeat with a new number, or our own message, would be answered); never trying again (one hiccup loses the
  reply).
- **Known limits**: if Intercom took a reply but does not show it yet when we read again, a second one goes out; the wait of
  at least 10 seconds makes this unlikely, not impossible. D-041 is only half there: after a staff member's answer OpsAgent
  is silent, but a new customer message gets a reply again until handover is built.

## D-092: How jobs are taken and tried again
- **Decided**: developer, 2026-12-23, with milestone 1's plan. **Status**: Accepted. Fills in D-038 and D-040.
- **Decision**: a worker takes a job for 60 seconds. If it stops, the job is free again after that. A failed try waits
  10 s, 30 s, 2 min, 5 min, 15 min, then 30 min: 7 tries over about 53 minutes, inside the hour the system spec allows. A
  request that Intercom refuses for good (a 4xx other than 429) is not tried again. The database allows one running job
  per conversation.
- **Why**: a stopped worker cannot say that it stopped, so the time limit says it instead. Each call to Intercom gives up
  after 10 seconds, so a healthy job ends well within 60.
- **Rejected**: keeping a database lock for the whole job (an open transaction while waiting for another company's server);
  a "worker is alive" signal (only needed for long jobs; agent runs may need it later); no limit on tries (a broken job
  would run for ever); a queue library (D-076).

## D-093: No message texts stored yet
- **Decided**: developer, 2026-12-23, with milestone 1's plan. **Status**: Accepted.
- **Decision**: we keep the numbers of the notice, conversation, message and customer, and never the text. The adapter
  drops it as soon as it has read who wrote.
- **Why**: a fixed reply does not need the text. What is not stored cannot leak and needs no deletion after 30 days
  (D-072). The milestone that first stores texts also builds that deletion.
- **Rejected**: storing the whole notice "in case we need it" (customer data without a use, and no deletion yet).

## D-094: Repository layout and versions
- **Decided**: developer, 2026-12-23, with milestone 1's plan. **Status**: Accepted. Fills in D-066, D-067 and D-075.
- **Decision**: `backend/` (OpsAgent: one image, started as the API or as the worker) and `demo-app/` (the fake startup
  app), each its own Python project with its own lock file. The approval screen gets `screen/` later. Python 3.14,
  PostgreSQL 18.
- **Why**: the demo app plays another company's system, so it must not be able to import our code. Both versions are a
  year old and supported for years.
- **Rejected**: one Python project for both (one wrong import and the "other company" is part of us); a repository each (two
  PRs for one change); Python 3.15 and PostgreSQL 19 (weeks old; the libraries and Neon may lag: own judgement, not
  checked).

## D-095: The tunnel for local work
- **Decided**: developer, 2026-12-23, with milestone 1's plan. **Status**: Accepted; narrowed by
  D-100 to showing the demo from the laptop. Fills in D-032 and D-067.
- **Decision**: Cloudflare's quick tunnel, started with everything else. OpsAgent does not know which tunnel is used.
- **Why**: free and without an account. The price: its address changes at each start, so the developer pastes the new one
  into Intercom each time.
- **Rejected**: ngrok's free plan (its address stays the same, which is nicer, but it needs one more account; easy to
  switch to when the pasting gets annoying); a tunnel on the developer's own domain (stable too, but the domain is planned
  for the hosted demo, D-080); no tunnel (Intercom cannot reach a laptop).

## D-096: Checks on every PR
- **Decided**: developer, 2026-12-23, with milestone 1's plan. **Status**: Accepted. Fills in D-081 and D-084.
- **Decision**: GitHub Actions runs, side by side: the backend's tests with a throwaway database, the demo app's tests,
  style, types and module borders, the working-method tests (which nothing ran automatically so far), and a search for
  committed keys. No job gets a key. After the first green run the developer makes these checks required on `main`.
- **Why**: the repository is public, so anyone can open a PR; a check that holds no key has nothing to steal.
- **Rejected**: tests against the real Intercom on every PR (needs a key, and fails when Intercom does); one job for
  everything (slower, and "red" says less).

## D-097: The helpdesk is Chatwoot, run by us
- **Decided**: developer, 2026-12-25, after a trial. **Status**: Accepted. Replaces the helpdesk of D-079; in D-083 the
  chat window is now Chatwoot's.
- **Decision**: the helpdesk is **Chatwoot**, the open-source community edition, in containers that we start ourselves:
  on the laptop, and on the demo's server (D-098). The version is pinned; the trial used 4.21.0.
- **Why**: Intercom refused the developer workspace, and could not say whether a public demo is allowed. Chatwoot is a real
  helpdesk with a chat window and an inbox, costs nothing, and nobody has to approve us.
- **Tried on the laptop, 2026-12-25**, with invented customers and through Chatwoot's API:

  | Ability | Result |
  |---|---|
  | A signed notice when a customer writes | Worked, 0.4 seconds; a changed text no longer fits the signature |
  | Read a conversation, reply, write a private note, assign to a person | Worked; the customer does not see the note |
  | Tell the customer, OpsAgent, staff and automatic messages apart | Worked; each is marked differently |
  | Know which customer it is | Worked; a missing or wrong proof was refused, and each customer saw only their own messages |
  | A key that can only read | **Not available** (D-100) |
  | Memory | About 1 GB for all of Chatwoot, with hardly any load |

- **Not tried**: the way through a tunnel, and heavier load. The chat window in a browser works (tried 2026-12-27, issue 19;
  `docs/integrations/chatwoot.md`).
- **Rejected**: Jira Service Management (D-079's backup; made for internal IT help, and a different chat experience);
  Chatwoot's own cloud (its free plan has had no API or webhooks since 16 July 2026; the plan with them costs $19 per agent a
  month); building a copy of a helpdesk ourselves (does not show that the agent works with a real product, D-079).
- **Known limits**: we look after it ourselves (updates, backups, memory), and employers know the names Intercom and Zendesk
  better. The adapter (D-053) keeps a later change of helpdesk small.

## D-098: The hosted demo on one server
- **Decided**: developer, 2026-12-25. **Status**: Accepted. Supersedes D-080.
- **Decision**: Chatwoot, OpsAgent, both databases, the demo app and the approval screen run on **one server**, with the same
  containers as on the laptop.
  1. **While building**: the laptop, at no cost. To show it to someone, a tunnel.
  2. **While applying for jobs**: a rented server. First choice is AWS on a new account's free credit. If that does not work
     out: OVHcloud's VPS-2 (8 GB, 4 cores, Mumbai) for one month.
  3. **Always**: a free page (Vercel) with a recorded walkthrough. The link on the résumé goes to this page, which points to
     the live demo while the server runs.
- **Why**: Chatwoot needs a server with memory anyway, and the rest fits beside it. One setup everywhere means that what is
  tested is what is shown, and no part sleeps.
- **What it changes from D-080**: the *page* lasts for good, the live demo does not.
- **What stays from D-080**: the daily cap on demo tickets and spend, the limit per visitor, the ready-made demo customers,
  and the message that the demo is resting.
- **Prices** (read 2026-12-24 and 25): VPS-2 953 rupees for one month without commitment, about 1,125 with 18% GST. AWS: $100
  of credit, up to $200, for 6 months **from the day the account is opened**, so it is opened only when applying starts.
- **Estimate, not measured**: 3.5 to 5.5 GB of the 8 GB. Measured before anything is rented. If 8 GB is too small, VPS-3
  (12 GB, about 1,621 rupees with GST) is a new question for the developer.
- **Not checked**: whether OVHcloud takes UPI or the developer's debit card, and whether AWS accepts the account.
- **Rejected**: D-080's Vercel, Fly.io and Neon together (three hosts to learn, and none for Chatwoot's memory); a server all
  year (mostly idle); Hostinger (24 months paid upfront).
- **Known limits**: if the server fails, everything fails; each part gets a memory limit so that one cannot starve the rest.
  We keep the server safe ourselves: only the web ports and SSH open, automatic updates, setup kept in scripts. OpsAgent has
  its own database, network and keys, apart from Chatwoot's.

## D-099: The budget with a server in it
- **Decided**: developer, 2026-12-25. **Status**: Accepted. Changes the limit and the hosting line of D-082; its rules on free
  plans, testing and the OpenRouter purchase stand.
- **Limit**: about **2,500 rupees over two months**, plus the Claude credit of D-082.

  | Item | Rupees |
  |---|---|
  | $10 of OpenRouter credit, once, not before 30 December 2026 | about 1,005, or 1,185 if GST is added |
  | One month of VPS-2, only if AWS's credit does not work out | about 1,125 |
  | Chatwoot | 0 |
  | **Total** | **about 2,130 to 2,310** |

- **What it means**: a second month of rented server does not fit (about 3,435 in total). That month runs on AWS's credit or
  on the laptop.
- **Rules**: OpenRouter's automatic top-up stays off. The demo gets its own OpenRouter key, with a spending limit if there is
  one. Nothing is bought without the developer's yes, and milestone 1 buys nothing.
- **Rejected**: Groq as the main route for gpt-oss-120b. It is open to the developer again, but costs $0.33 / $0.71 per
  million tokens against $0.03 / $0.15 at OpenRouter's cheapest host (read 2026-12-25), and our tickets are mostly input. It
  stays possible for a fast live demo.

## D-100: How OpsAgent connects to Chatwoot
- **Decided**: developer, 2026-12-26, by approving PR #32. **Status**: Accepted. History: proposed by the agent on 2026-12-25, from
  the trial and Chatwoot's code at version 4.21.0. Fills in D-032, D-074 and D-091; narrows D-095.
- **Decision**:
  1. **Notices come from Chatwoot's bot, not from its general webhooks.** OpsAgent is an "agent bot" of the inbox. Chatwoot
     repeats a bot's notice when our answer is 429 or 500, 3 tries in all; a general webhook is never repeated. So when we
     cannot save, we answer **500**; 503 is not repeated (tried).
  2. **A repeat is recognised by the customer's message number**, which is inside the signed text. Rejected: the header
     `X-Chatwoot-Delivery`, because the signature does not cover it, so a copied notice could carry a new one.
  3. **A notice signed more than 5 minutes ago is refused.** The time is part of what is signed, and each new try is signed
     again.
  4. **Two keys.** The bot's key replies, writes notes and assigns; it cannot list messages, contacts, staff or settings.
     Reading needs the key of a staff account made only for that, "OpsAgent reader". **That key could also write**, so here
     D-074's second layer is missing: only the reading code gets it, and a test proves that the reading code sends nothing.
  5. **No tunnel for building.** Chatwoot and OpsAgent run on the same laptop and reach each other directly. For this,
     Chatwoot needs `SAFE_FETCH_ALLOW_PRIVATE_NETWORK=true`. A tunnel is needed only to show the demo to someone else.
  6. **The customer's proof** is a code our server makes from the customer's number (HMAC-SHA256), and the inbox refuses
     anyone without it. It does not expire, unlike Intercom's token. Known limit: a stolen code works until the inbox's secret
     is changed.
- **Known limit**: Chatwoot gives up within seconds, and at once when nothing answers. A message written while
  our API is off is therefore not answered, although it is still in Chatwoot. The regular check that finds such messages
  therefore moves from milestone 4 to milestone 2 (roadmap).
- **Rejected**: reading with the bot's key alone (it shows only the newest message, which can be a staff note or an automatic
  one, so the rule of D-091 could not be kept).
