# Roadmap: a draft order

**Status**: draft order, agreed by the developer on 2026-12-23. It can change at any time. It approves nothing: the
developer still approves each milestone separately, before its spec is written (`.claude/sdlc.md`, step 1).

The user stories are those of [the system spec](000-system/spec.md). Each story stands at the milestone that finishes
it; some start earlier.

| # | Milestone | User stories it finishes |
|---|---|---|
| 0 | Working method (`001-working-method`) | none |
| 1 | Walking skeleton: a message in, a fixed reply out (`002-walking-skeleton`) | none |
| 2 | Test tickets and version comparison, first used on picking the ticket type; the check for missed messages (D-100) | 4 |
| 3 | How-to questions answered from help articles | 2 |
| 4 | Billing look-ups (read-only) and clean handover to a person | 7 |
| 5 | Refund proposals judged by fixed rules, under attack tickets; no money moves | 3 |
| 6 | Approval screen, and the refund made exactly once | 1 |
| 7 | Shadow mode: replay a month of past tickets, with the report | 5 |
| 8 | Hosted demo with visitor limits (D-098) | none |
| 9 | The lead's controls: sending modes, limits, reminders | 9 |
| 10 | Account, bug and usage questions | 6 |
| 11 | Plan changes and cancellations | 8 |
| 12 | The full story of any ticket, also for the lead's own AI assistant | 10, 12 |
| 13 | Small model for the ticket type, compared with the alternatives | 11 |

## Why this order
- **Measuring comes before answering** (D-005), so every later change has numbers. Test tickets grow with each new
  ticket type.
- **Attacks come before refunds**, so the rules are proven before money can move, even in test mode.
- **Shadow mode comes right after the four P1 stories** (1 to 4), because it is the pitch. Its first report hands over
  ticket types T3 to T6; it can be run again after milestone 11.
- **The hosted demo waits until there is something to show** (D-086).
- **Stories 10 and 12 go together**: both read the records of one ticket.

## Known limits
- At about a week each, the whole list takes about three months. The budget in D-099 covers two, which ends around
  milestone 8.
- The regular check for messages that never arrived (part of FR-001) is part of milestone 2, moved forward
  from milestone 4 because Chatwoot does not repeat a notice when nothing answers (D-100).
