# Walking skeleton: design of milestone 1

**Status**: approved together with `specs/002-walking-skeleton/plan.md`; its Status line counts.
**Serves**: `specs/002-walking-skeleton/spec.md`. **Decisions**: D-090 to D-097, D-100.

It is the first working slice of [the system design](system-design.md): the same parts, without the agent, the rules, the
approvals and the actions.

Colours: blue = people, green = what we build, grey = outside systems, red = can change something outside.

## 1. The parts, and what passes between them

```mermaid
flowchart LR
    ana(["Ana<br/>demo customer"])
    dev(["Developer<br/>also plays the staff"])

    page["Demo app<br/>one page"]
    window["Chat window<br/>Chatwoot's"]
    chatwoot["Chatwoot<br/>helpdesk, run by us"]

    subgraph opsagent["OpsAgent"]
        api["API<br/>checks the signature,<br/>saves, confirms"]
        db[("Database<br/>notices, jobs,<br/>replies, steps")]
        worker["Worker<br/>reads the conversation,<br/>decides if a reply is due"]
        send["Send step<br/>holds the bot key"]
        story["Story command"]
    end

    ana -->|"picks a customer"| page
    page -->|"proof of who it is"| window
    ana <-->|"message, reply"| window
    window <--> chatwoot
    chatwoot -->|"signed notice"| api
    api -->|"notice and job,<br/>saved together"| db
    worker <-->|"takes a job,<br/>saves each step"| db
    worker -->|"who wrote last?<br/>reader key"| chatwoot
    worker -->|"a reply is due"| send
    send -->|"the fixed text"| chatwoot
    dev -->|"conversation number"| story
    db -->|"steps in order"| story

    classDef person fill:#dbeafe,stroke:#1d4ed8,color:#111
    classDef ours fill:#dcfce7,stroke:#15803d,color:#111
    classDef outside fill:#f3f4f6,stroke:#6b7280,color:#111
    classDef danger fill:#fee2e2,stroke:#b91c1c,color:#111
    class ana,dev person
    class page,api,db,worker,story ours
    class window,chatwoot outside
    class send danger
```

The demo app is ours to build but plays another company's system, so it never talks to OpsAgent directly.

## 2. One message over time, with the bad moment in it

```mermaid
sequenceDiagram
    autonumber
    actor Ana
    participant C as Chatwoot
    participant A as API
    participant D as Database
    participant W as Worker

    Ana->>C: "How do I export a project?"
    C->>A: Notice, signed
    A->>A: Is the signature right?
    A->>D: Save notice and job together
    A-->>C: Received
    opt The same notice again
        C->>A: Same message number
        A->>D: Already there: note the repeat, no new job
        A-->>C: Received
    end
    W->>D: Take the job for 60 seconds
    W->>C: Read the conversation
    C-->>W: Newest message: Ana's
    W->>D: Note: about to answer this message
    W->>C: Send the fixed reply
    C->>Ana: The reply
    alt All is well
        C-->>W: Done, reply number
        W->>D: Save the reply number, job done
    else The worker stops right here
        Note over W,D: After 60 seconds the job is free again
        W->>D: Take the job again
        W->>C: Read the conversation
        C-->>W: Newest message: our own reply
        W->>D: Already answered, job done
    end
```

Nothing in Chatwoot's reply call recognises a repeated reply (`sources.md`). So the conversation itself is the proof:
if our reply is
already the newest message, there is nothing to send.

## 3. A job's states

```mermaid
stateDiagram-v2
    [*] --> Waiting: saved with its notice
    Waiting --> Running: a worker takes it for 60 seconds
    Running --> Done: replied, or nothing to do
    Running --> Waiting: try again later, or the 60 seconds ran out
    Running --> Failed: refused by Chatwoot, or the 7th try failed
    Done --> [*]
    Failed --> [*]
```

The database allows one running job per conversation, so two jobs never answer the same person at the same moment.

## What happens when something stops

| What stops | What happens | Lost or answered twice? |
|---|---|---|
| **API** | Chatwoot does not try again when nothing answers. The regular check comes later (roadmap) | **The reply is missing.** The message is still in Chatwoot |
| **Worker** | Jobs wait. A half-done job is free again after 60 seconds | No |
| **Database** | The API answers 500, and Chatwoot tries again, 3 tries within seconds | Not twice; missing if it lasts longer than that |
| **Chatwoot, when we reply** | 7 tries over about 53 minutes, then the story says "failed" | Not twice; the failure is visible |

Pictures of these drawings are in `rendered/` (`m1-*.png`).
