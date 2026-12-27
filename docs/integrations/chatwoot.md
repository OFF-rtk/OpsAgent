# Chatwoot: what really works

Chatwoot 4.21.0, community edition, started with `helpdesk/start.py` on the developer's laptop (Fedora Linux) and tried with
`trials/chatwoot/trial.py`. All customers and texts were invented. The run counted here was on 2026-12-27 (UTC: the evening
of the 26th), on a Chatwoot started from nothing. Earlier runs that evening gave the same results.

## The abilities

| Ability | Result | Date | What came back |
|---|---|---|---|
| Signed notice | **worked** | 2026-12-27 | The signature fits; with one character added to the text it no longer does |
| Read | **worked** | 2026-12-27 | 200, the messages in order, with the reader's key. The bot's key gets 401 for the list |
| Reply | **worked** | 2026-12-27 | 200, from the bot: the customer sees it, another customer does not |
| Private note | **worked** | 2026-12-27 | 200, `private: true`: in the inbox, not in the customer's window |
| Assign | **worked** | 2026-12-27 | 200, the conversation then belongs to the staff member |
| Read-only key | **did not work** | 2026-12-27 | The reader's key also posted a reply (200), which looks like a staff member's. Known and accepted: D-100 |
| Chat window in a browser | **worked** | 2026-12-27 | Chromium 161, without a visible window: message written, reply seen in the same chat |

## The questions

### Which notices are repeated?
Only what the bot gets, and only after two of our answers. Tried with one customer per case:

| Our answer | The notice arrived | Seconds between |
|---|---|---|
| 500 | 3 times | 3.3 and 6.6 (another run: 4.9 and 6.1) |
| 429 | 3 times | 9.7 and 4.6 (another run: 4.6 and 6.1) |
| 503 | once | - |
| 401 | once | - |
| the connection ends without an answer | once | - |
| nothing listens at the address | never, also not after we listened again | - |

So a database problem is answered with 500, and a message written while our API is off is missed (D-100). When the third try
fails too, Chatwoot changes the conversation from `pending` to `open`, which shows it to the staff.

### What stays the same in a repeat?
The message number, the whole text and the header `X-Chatwoot-Delivery`. The time and the signature are new each time. Only
the message number is used against repeats, because the signature does not cover the header (D-100).

### Which automatic messages does Chatwoot post, and which can be switched off?
All of them, per inbox. An automatic message has type 3 in a conversation and `"template"` in a notice, and no sender.

| Automatic message | At first | When it comes |
|---|---|---|
| "Give the team a way to reach you" and a field for the email address | on | After a customer's first message, unless Chatwoot knows their email address |
| A greeting | off | After a customer's first message |
| "We are away" | off | Outside the working hours |

The trial saw the first one, and saw it stay away for a customer whose email address came with the proof. The switches
themselves were tried once by hand on 2026-12-27, in Chatwoot's own console, and undone. Type 2 is not a message but a line
about something that happened, such as an assignment.

They also send notices, and so do our own replies: OpsAgent must look only at `message_type: "incoming"`.

### How does it name the signed-in customer?
With the number our server signed, as `sender.identifier` in the notice. A customer without a proof, or with a wrong one, is
refused (401).

### How much memory does it use?
About 1.1 GB after the trial, with one visitor at a time: background work 574 MB, pages and API 444 MB, PostgreSQL 85 MB,
Redis 7 MB. The limits in `helpdesk/compose.yaml` add up to 3.6 GB.

## Good to know for the next issues
- **Order**: the times of messages are whole seconds, so several can be equal. The list comes in order, the newest last, and
  at most 20 at a time (the 20 is from the code).
- **A private note is type 1**, like a reply, with `private: true`. The newest message can therefore be a note that the
  customer never saw (issue 23).
- **Two spellings of one type**: a notice says `"incoming"`, `"outgoing"`, `"template"`; a conversation says 0, 1, 3.
- **Command-line tools get an empty page** (204) for the chat window, because Chatwoot takes them for a search engine. Only a
  browser shows whether it works.
- **A new Chatwoot shows a form for its first administrator** to anyone who opens it, even when accounts already exist.
  `helpdesk/seed.rb` switches it off. On the rented server this must happen before the address is public.
- **The staff's inbox works**: the staff member signed in with a browser and saw the reply, the note and the conversation
  assigned to them.
- **Only this laptop reaches it**: on every other address of the laptop, nothing answered on Chatwoot's port.

## Two customers in one browser
Tried on 2026-12-27 with the demo app (issue 24), in one tab of Chromium 161 without a visible window.

The chat window keeps the session on **our** page, in two cookies: `cw_conversation` and `cw_user_<website token>`. A page
for the next customer that leaves them there opens the window with the earlier customer's session. It changes over only
when Chatwoot accepts the new proof; with that request blocked, Ben's window showed Ana's message. The demo app therefore
expires both cookies each time it sends a customer's page. With that, Ana, Ben, Ana, Ben each saw only their own messages,
also with the request blocked, after the Back button, and in two tabs. Each got their conversation back.

`window.$chatwoot.reset()` removes the same two cookies, but only after the window has already loaded, and `chatwoot:ready`
does not come again afterwards (read in `sdk.js` of 4.21.0).

## Not tried
A chat window behind a tunnel, Firefox and phones, and many visitors at once.
