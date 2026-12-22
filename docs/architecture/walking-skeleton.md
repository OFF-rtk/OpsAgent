# Walking skeleton: design of milestone 1

**Status**: approved together with `specs/002-walking-skeleton/plan.md`; its Status line counts.
**Serves**: `specs/002-walking-skeleton/spec.md`. **Decisions**: D-090 to D-096.

It is the first working slice of [the system design](system-design.md): the same parts, without the agent, the rules, the
approvals and the actions.

Colours: blue = people, green = what we build, grey = outside systems, red = can change something outside.

## 1. The parts, and what passes between them

```mermaid
flowchart LR
    ana(["Ana<br/>demo customer"])
    dev(["Developer<br/>also plays the staff"])

    page["Demo app<br/>one page"]
    window["Chat window<br/>Intercom's"]
    intercom["Intercom<br/>helpdesk"]
    tunnel["Tunnel<br/>temporary public address"]

    subgraph opsagent["OpsAgent"]
        api["API<br/>checks the signature,<br/>saves, confirms"]
        db[("Database<br/>notices, jobs,<br/>replies, steps")]
        worker["Worker<br/>reads the conversation,<br/>decides if a reply is due"]
        send["Send step<br/>holds the reply key"]
        story["Story command"]
    end

    ana -->|"picks a customer"| page
    page -->|"signed identity"| window
    ana <-->|"message, reply"| window
    window <--> intercom
    intercom -->|"signed notice"| tunnel
    tunnel -->|"same notice"| api
    api -->|"notice and job,<br/>saved together"| db
    worker <-->|"takes a job,<br/>saves each step"| db
    worker -->|"who wrote last?<br/>read key"| intercom
    worker -->|"a reply is due"| send
    send -->|"the fixed text"| intercom
    dev -->|"conversation number"| story
    db -->|"steps in order"| story

    classDef person fill:#dbeafe,stroke:#1d4ed8,color:#111
    classDef ours fill:#dcfce7,stroke:#15803d,color:#111
    classDef outside fill:#f3f4f6,stroke:#6b7280,color:#111
    classDef danger fill:#fee2e2,stroke:#b91c1c,color:#111
    class ana,dev person
    class page,api,db,worker,story ours
    class window,intercom,tunnel outside
    class send danger
```

The demo app is ours to build but plays another company's system, so it never talks to OpsAgent directly.

## 2. One message over time, with the bad moment in it

```mermaid
sequenceDiagram
    autonumber
    actor Ana
    participant I as Intercom
    participant A as API
    participant D as Database
    participant W as Worker

    Ana->>I: "How do I export a project?"
    I->>A: Notice, signed
    A->>A: Is the signature right?
    A->>D: Save notice and job together
    A-->>I: Received
    opt The same notice again
        I->>A: Same number
        A->>D: Already there: note the repeat, no new job
        A-->>I: Received
    end
    W->>D: Take the job for 60 seconds
    W->>I: Read the conversation
    I-->>W: Newest message: Ana's
    W->>D: Note: about to answer this message
    W->>I: Send the fixed reply
    I->>Ana: The reply
    alt All is well
        I-->>W: Done, reply number
        W->>D: Save the reply number, job done
    else The worker stops right here
        Note over W,D: After 60 seconds the job is free again
        W->>D: Take the job again
        W->>I: Read the conversation
        I-->>W: Newest message: our own reply
        W->>D: Already answered, job done
    end
```

Intercom has no way to recognise a repeated reply (`sources.md`). So the conversation itself is the proof: if our reply is
already the newest message, there is nothing to send.

## 3. A job's states

```mermaid
stateDiagram-v2
    [*] --> Waiting: saved with its notice
    Waiting --> Running: a worker takes it for 60 seconds
    Running --> Done: replied, or nothing to do
    Running --> Waiting: try again later, or the 60 seconds ran out
    Running --> Failed: refused by Intercom, or the 7th try failed
    Done --> [*]
    Failed --> [*]
```

The database allows one running job per conversation, so two jobs never answer the same person at the same moment.

## What happens when something stops

| What stops | What happens | Lost or answered twice? |
|---|---|---|
| **API, under a minute** | Intercom sends the notice once more after about a minute | No |
| **API or tunnel, longer** | Intercom gives up on that notice. The regular check comes later (roadmap, milestone 4) | **The reply is missing.** The message is still in Intercom |
| **Worker** | Jobs wait. A half-done job is free again after 60 seconds | No |
| **Database** | The API does not confirm, so Intercom sends once more | Not twice; missing if it lasts longer than a minute |
| **Intercom, when we reply** | 7 tries over about 53 minutes, then the story says "failed" | Not twice; the failure is visible |

Pictures of these drawings are in `rendered/` (`m1-*.png`).
