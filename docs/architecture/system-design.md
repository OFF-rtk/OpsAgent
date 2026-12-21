# OpsAgent: system design

**Status**: approved by the developer, 2026-12-20. **Serves**: `specs/000-system/spec.md`.
**Decisions**: `.claude/decisions.md`; the IDs below point there. No products are named: the stack is D-010.

The drawings are text (Mermaid). GitHub shows them as pictures; ready-made pictures are in `rendered/`.

Colours: blue = people, green = what we build, grey = outside systems, red = can change something outside.

## 1. Context: who and what OpsAgent deals with

```mermaid
flowchart LR
    ana(["Ana<br/>customer"])
    priya(["Priya<br/>support agent"])
    lead(["Support lead"])
    assistant["Lead's own AI assistant"]

    ops["OpsAgent"]

    helpdesk["Helpdesk"]
    billing["Billing<br/>test mode"]
    app["Startup's app<br/>a fake one we build"]
    kb["Help articles<br/>and policies"]
    issues["Engineering issues"]
    model["Model provider"]

    ana <-->|"emails"| helpdesk
    helpdesk -->|"tickets, replies,<br/>sender checks"| ops
    ops -->|"replies, drafts,<br/>handovers"| helpdesk
    priya -->|"takes over tickets"| helpdesk
    priya -->|"approves or rejects"| ops
    lead -->|"sets limits and modes,<br/>approves larger amounts"| ops
    assistant -->|"reads one ticket's records"| ops

    ops -->|"reads charges<br/>refunds, changes plan"| billing
    ops -->|"reads account and errors<br/>sends password reset"| app
    ops -->|"reads articles"| kb
    ops -->|"finds, opens, comments"| issues
    ops -->|"ticket and facts in,<br/>structured answer out"| model

    classDef person fill:#dbeafe,stroke:#1d4ed8,color:#111
    classDef ours fill:#dcfce7,stroke:#15803d,color:#111
    classDef outside fill:#f3f4f6,stroke:#6b7280,color:#111
    class ana,priya,lead person
    class ops ours
    class helpdesk,billing,app,kb,issues,model,assistant outside
```

Ana never talks to OpsAgent directly: everything goes through the helpdesk (D-019).

## 2. Containers: the running parts

"Container" here means any running part, such as a program or a database.

```mermaid
flowchart TB
    people(["Priya and the lead"])
    assistant["Lead's own AI assistant"]
    helpdesk["Helpdesk"]

    subgraph opsagent["OpsAgent"]
        screen["Approval screen<br/>runs in the browser"]
        api["API process<br/>answers quickly, never runs the agent"]
        db[("OpsAgent database<br/>tickets, steps, jobs, approvals,<br/>audit, settings, article sections")]
        worker["Worker process<br/>runs the agent, the rules, the actions<br/>and the scheduler"]
    end

    sources["Read only<br/>billing, startup's app,<br/>articles, issues, helpdesk"]
    targets["Can change something<br/>billing, startup's app,<br/>issues, helpdesk"]
    model["Model provider"]

    people --> screen
    screen -->|"asks for waiting requests<br/>every few seconds, sends decisions"| api
    helpdesk -->|"signed message:<br/>new ticket or reply"| api
    assistant -->|"signed-in, read-only<br/>question about one ticket"| api
    api -->|"saves the event and a job,<br/>or a decision and a job"| db
    worker -->|"takes jobs,<br/>saves every step"| db
    worker -->|"look-ups<br/>read-only keys"| sources
    worker -->|"actions and replies<br/>separate keys, after the rules"| targets
    worker -->|"prompt and facts"| model

    classDef person fill:#dbeafe,stroke:#1d4ed8,color:#111
    classDef ours fill:#dcfce7,stroke:#15803d,color:#111
    classDef outside fill:#f3f4f6,stroke:#6b7280,color:#111
    classDef danger fill:#fee2e2,stroke:#b91c1c,color:#111
    class people person
    class screen,api,db,worker ours
    class helpdesk,assistant,sources,model outside
    class targets danger
```

- The API and the worker never call each other. They meet in the database, so if one stops, the other's work
  waits safely (D-038, D-066).
- The startup's app is drawn outside on purpose: it plays another company's system, with its own database (D-014).
- The fine-tuned small model (D-062) comes in a later milestone. Where it runs is part of D-010.

### The same parts in three situations

| | Live | Shadow mode | Automated tests |
|---|---|---|---|
| Tickets come from | Helpdesk | Imported past tickets | Test tickets |
| Look-ups read | Real systems (test mode) | Records as they were then | Records that come with each ticket |
| Actions and replies | Carried out | Only written down | Only written down |
| Keys that can change something | Yes | **None** | **None** |

## 3. Inside the worker: where untrusted text meets power

```mermaid
flowchart TB
    ticket["Ticket from the database"] --> gate["Sender and account check<br/>plain code"]
    gate -->|"account matched, or none:<br/>how-to questions only"| type["Ticket type<br/>small model call"]

    subgraph untrusted["Reads untrusted text: can be fooled, holds no power"]
        type --> agent["Agent loop<br/>model chooses look-ups"]
        agent <-->|"asks, gets facts"| tools["Look-up tools<br/>read only, account fixed by code"]
        agent --> proposal["Structured answer<br/>reply, proposed action, sources"]
    end

    proposal ==>|"trust boundary"| checks["Answer check<br/>shape, values, sources"]

    subgraph trusted["Plain code: decides and acts"]
        checks --> rules{"Rules<br/>limits, evidence, mode"}
        rules -->|"within limits,<br/>auto mode"| actions["Actions<br/>refund, plan, reset, issue<br/>holds the act keys"]
        rules -->|"needs a person"| approval["Approval request"]
        approval -->|"approved by a person"| recheck["Check the facts again"]
        recheck --> actions
        rules -->|"answer only"| replycheck["Reply check<br/>links, accounts, claims"]
        actions --> replycheck
        replycheck --> send["Send, draft or only record<br/>holds the helpdesk key"]
    end

    human(["A person takes over"])
    gate -.->|"failed sender check"| human
    type -.->|"T7, T8, asked for a person"| human
    checks -.->|"fails twice"| human
    rules -.->|"not allowed, or<br/>evidence incomplete"| human
    approval -.->|"rejected or withdrawn"| human
    recheck -.->|"facts changed"| human

    classDef risky fill:#fef3c7,stroke:#b45309,color:#111
    classDef ours fill:#dcfce7,stroke:#15803d,color:#111
    classDef danger fill:#fee2e2,stroke:#b91c1c,color:#111
    classDef person fill:#dbeafe,stroke:#1d4ed8,color:#111
    class type,agent,tools,proposal risky
    class ticket,gate,checks,rules,approval,recheck,replycheck ours
    class actions,send danger
    class human person
```

The thick arrow is the trust boundary (D-055). Everything above it may be fooled by what a customer wrote. The only
other way out of that area is handing the ticket to a person, which is always safe.

Follow the arrows into **Actions**: one comes from the rules, the other from a person's approval. There is no third.
**Send** is red too, because a reply reaches a customer: it can only be reached through the reply check.

Left out to keep it readable: a question to the customer travels like any reply, and an approver's "more
information" goes back to the look-ups once (drawing 5).

## 4. One flow over time: Ana's $29 refund

```mermaid
sequenceDiagram
    autonumber
    actor Ana
    participant H as Helpdesk
    participant A as API
    participant D as Database
    participant W as Worker
    participant M as Model
    participant B as Billing
    actor Priya

    Ana->>H: "I was charged twice"
    H->>A: New ticket 123, signed
    A->>D: Save event and job together
    A-->>H: Received
    W->>D: Take the job
    W->>W: Sender check, match Ana's account
    W->>M: What type is this?
    M-->>W: T2 billing
    loop Until it can answer, within the limits
        W->>M: Ticket and facts so far
        M-->>W: Look up charges, then the policy
        W->>B: Ana's charges (read-only key)
        B-->>W: Two charges of $29
        W->>D: Save the step
    end
    M-->>W: Propose $29 refund, with sources
    W->>W: Answer check, then rules: above $20
    W->>D: Save approval request, run stops
    opt T2 is in auto mode
        W->>H: Holding reply, promises nothing
        H->>Ana: Email
    end

    Note over A,Priya: Minutes or hours pass. Nothing is kept running.

    Priya->>A: Opens the screen
    A-->>Priya: Request with evidence
    Priya->>A: Approve
    A->>D: Approved, audit record and refund job, all together
    W->>D: Take the refund job
    W->>B: Check the charges again
    B-->>W: Still two, none refunded
    W->>B: Refund $29 (act key, unique action key)
    B-->>W: Done
    W->>D: Save result and audit record
    W->>W: Reply check
    W->>H: Send or draft the reply
    H->>Ana: "Your $29 refund is on its way"
```

The unique action key lets billing recognise a repeat, so trying again after a lost answer cannot refund twice (D-037).

## 5. State machines: which moves are allowed

Any move not drawn is refused (D-040).

### Approval request

```mermaid
stateDiagram-v2
    [*] --> Pending: evidence complete
    Pending --> Approved: a person within their limit
    Pending --> Rejected: a person, with a reason
    Pending --> Gathering: more information, first time only
    Gathering --> Pending: found
    Gathering --> HandedOver: not found
    Pending --> HandedOver: more information, second time
    Pending --> Withdrawn: customer takes it back or wants a person
    Gathering --> Withdrawn: same
    Approved --> Completed: facts checked again, action done
    Approved --> HandedOver: facts changed or action refused
    Completed --> [*]
    Rejected --> [*]
    Withdrawn --> [*]
    HandedOver --> [*]
```

Only a person leads to Approved. Reminders and passing to the lead change who is asked, not the state (D-027).

### Ticket, as OpsAgent sees it

```mermaid
stateDiagram-v2
    [*] --> New
    New --> Working: a worker takes it
    Working --> WaitingCustomer: asked a question
    WaitingCustomer --> Working: customer replied
    Working --> WaitingApproval: request made
    WaitingApproval --> Working: decision made
    Working --> Resolved: reply sent or drafted
    Resolved --> Working: customer wrote again
    New --> WithHuman: failed sender check
    Working --> WithHuman: any handover reason
    WaitingCustomer --> WithHuman: wants a person
    WaitingApproval --> WithHuman: rejected, withdrawn or handed over
    Resolved --> WithHuman: wants a person
    WithHuman --> Working: only if a person hands it back
```

### Agent run

```mermaid
stateDiagram-v2
    [*] --> Queued
    Queued --> Running
    Running --> WaitingCustomer
    Running --> WaitingApproval
    WaitingCustomer --> Running: new job continues from saved steps
    WaitingApproval --> Running: new job continues from saved steps
    Running --> Finished: resolved, handed over or failed
    WaitingCustomer --> Finished: a person took over
    WaitingApproval --> Finished: a person took over
    Finished --> [*]
```

### Job

```mermaid
stateDiagram-v2
    [*] --> Waiting
    Waiting --> Running: a worker locks it
    Running --> Done
    Running --> Waiting: failed, try later
    Running --> Failed: too many tries, alert a person
    Done --> [*]
    Failed --> [*]
```

## What happens when something stops

| What stops | What happens | Is anything lost or done twice? |
|---|---|---|
| **API** | Helpdesk sends again later; the regular check finds the rest. The screen does not load. | No |
| **Worker** | Tickets and approved actions wait as jobs, then continue from the last saved step | No |
| **Database** | Nothing can be saved, so nothing is done. The API refuses events and the helpdesk sends again. | No. This is the one part everything needs |
| **Helpdesk** | No new tickets; replies wait as jobs | No |
| **Billing** | Look-ups and refunds are tried again for an hour, then a person takes over | No: unique action keys |
| **Model provider** | Runs are tried again later, then a person takes over | No |
| **Startup's app or articles** | Only tickets that need them wait, then a person takes over | No |

## What to check before approving

1. Does every arrow say what passes along it?
2. Can you follow Ana's ticket in drawing 4 and find each part in drawing 2?
3. In drawing 3, is there any way into **Actions** that skips the rules?
4. Does the table above describe something you would accept for each failure?

## Known limits

- The agent and the actions run in the same process. They are kept apart by module borders checked at build time
  (D-066) and by separate keys (D-074), not by separate machines.
- Not every vendor offers read-only keys. Where one does not, only the module border remains, and we write it down.
- If a customer asks for a person just after Priya approves, the refund may already be under way. The person taking
  over sees that it was approved (D-073).
