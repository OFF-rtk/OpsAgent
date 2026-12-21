# Ticket flow: what the agent does with one ticket

Built only from decisions already made (D-011 to D-030, updated for D-070, D-071 and D-073). It shows *what* happens, not how it is built:
no technologies. `HUMAN` means the ticket is assigned to a support person in the helpdesk with the agent's
summary and evidence, and the customer is told a person will reply.

```
 Ana emails support ──► Helpdesk creates ticket #123 (sender, message, earlier tickets)
                              │
                              ▼
 ① OpsAgent receives the ticket                                   (how: topic A2)
                              │
                              ▼
 ② Did the email pass sender checks? ──── no ────► HUMAN          (D-018)
                              │ yes
                              ▼
 ③ Find the account whose email = the sender                      (D-015)
      ├─ no such account ──► answer T1 only; else ask to write from the account's email (D-022)
      ├─ asks about someone else's account ──► HUMAN
                              │ found
                              ▼
 ④ What kind of ticket is it?                                     (D-012)
      ├─ customer wrote "human" ─────────► HUMAN                   (D-021)
      ├─ T7 legal / data deletion / complaint ──► HUMAN + summary
      ├─ T8 manipulation attempt ─────────► refuse + HUMAN, never act
      ├─ unclear ──► ask ONE question ──► wait for the reply ──► back to ①
                              │ T1–T6
                              ▼
 ⑤ Investigate (read only, this account only)                     (D-013)
      T1 how-to ........ knowledge base
      T2 billing ....... billing (charges, invoices) + refund policy
      T3 plan change ... billing (subscription) + cancellation policy
      T4 login ......... startup app (account, login history)
      T5 bug ........... startup app (error logs) + known issues
      T6 limits ........ startup app (plan, seats) + knowledge base
                              │
                              ▼
 ⑥ Do the records match what the customer says? ── no ──► HUMAN, both versions   (D-017)
                              │ yes
                              ▼
 ⑦ What's the outcome?
      ├─ ANSWER (T1, T6, most T5) ─────────────────────────────────────────┐
      │                                                                    │
      ├─ ACTION (refund, plan change, password reset) ─► ⑧ check the rules │
      │      ├─ within limits, auto mode ────► do it ──────────────────────┤
      │      ├─ evidence list incomplete (D-026):                          │
      │      │     source didn't answer ─► retry later                     │
      │      │     no match found ─► ask customer for pointers, look up again;
      │      │                       still nothing ─► HUMAN                │
      │      ├─ above the limit, a cancellation, a plan change that raises the bill
      │      │  or doesn't fit (D-071), or any action in draft mode (D-070) ─► APPROVAL QUEUE
      │      │        ├─ Priya approves ──────► do it ─────────────────────┤
      │      │        ├─ Priya rejects ───────► HUMAN writes reply (D-023)  │
      │      │        ├─ needs more info ─► agent gathers once ─► back to Priya;
      │      │        │                     still not enough ─► HUMAN (D-026)│
      │      │        (meanwhile Ana gets a holding reply in auto mode, D-024)│
      │      │        (no answer ─► reminder ─► lead; never auto-approve, D-027)│
      │      │        (approver limits D-028; no editing D-029; on our screen D-030)│
      │      │        (before doing it: re-check the facts, D-027)            │
      │      │        (Ana wants a person or takes it back ─► withdrawn, HUMAN, D-073)│
      │      └─ change email, remove 2FA ─► HUMAN (D-018)                   │
      │                                                                    │
      ├─ BUG CONFIRMED (T5) ─► search GitHub issues ─► link or open one ───┤  (D-016)
      │                                                                    │
      └─ CAN'T RESOLVE ──────► HUMAN + summary + evidence                  │
                                                                           ▼
 ⑨ Write the reply: says it's from an AI, "write 'human' any time"        (D-021)
                              │
                              ▼
 ⑩ Send according to this ticket type's mode                              (D-020)
      shadow ─► recorded only │ draft ─► a human sends it │ auto ─► sent now
                              │
                              ▼
 ⑪ Record everything: evidence, each step, model/prompt/policy versions, who approved
                              │
                              ▼
 Ana replies? ──► back to ① with the whole thread                         (D-019)
              (after 2 agent questions without progress, or frustration ─► HUMAN, D-025)
```

## Every way a ticket reaches a human
| Step | Reason |
|---|---|
| ② | The email failed sender checks |
| ③ | The customer asks about an account that isn't theirs |
| ④ | The customer asked for a human; legal, data deletion or complaint (T7); manipulation (T8) |
| ⑥ | The records disagree with the customer's story |
| ⑦ | The agent can't resolve it |
| ⑧ | Evidence for an approval can't be completed, or is still not enough after one more round (D-026) |
| ⑧ | Approval rejected (D-023) |
| loop | 2 agent questions without progress, or the customer is frustrated (D-025) |

## Questions this flow raised, now decided
- Q1 sender matches no account → D-022
- Q2 approval rejected → D-023
- Q3 what the customer hears while waiting → D-024
- Q4 limit on back-and-forth → D-025
- Developer's follow-up: not enough evidence to approve or reject → D-026 (Accepted)
