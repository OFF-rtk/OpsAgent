# Trial: what does Intercom's free workspace let us do?

`trial.py` tries Intercom for real: a customer writes in the chat window, the notice arrives through a temporary tunnel, its
signature is checked, and then the script reads, replies, writes an internal note and assigns to a person. What came back is
in [docs/integrations/intercom.md](../../docs/integrations/intercom.md). It is kept so that it can be run again.

It needs Python 3.12 or newer and Docker Desktop, and nothing to install. It never prints or saves a key.

## Once: the workspace and the keys

Only the developer does this. Agents never see or type a key.

1. **Workspace.** Sign up at https://www.intercom.com/signup/developer. It is free. If a page asks for a card, stop.
2. **Two apps.** In the [Developer Hub](https://app.intercom.com/a/apps/_/developer-hub) click **New App**, twice, each time
   for this workspace: `OpsAgent reading` and `OpsAgent replying`.
3. **Permissions.** In each app: **Configure > Authentication**, edit, tick only these, untick all others, save.

   | App | Tick only |
   |---|---|
   | OpsAgent reading | Read conversations |
   | OpsAgent replying | Write conversations; Read admins; Write users and companies |

   "Read admins" tells the script whose key it is. "Write users and companies" creates the invented customer; only this
   trial needs it.
4. **Keys.** Copy `.env.example` to `.env` in the repository's main folder and fill in, without quotes:

   | Name | Where it is |
   |---|---|
   | `INTERCOM_APP_ID` | the workspace's ID: the letters after `/apps/` in the address bar when Intercom is open |
   | `INTERCOM_READ_TOKEN` | app `OpsAgent reading`: Configure > Authentication, access token |
   | `INTERCOM_CLIENT_SECRET` | app `OpsAgent reading`: the Basic Info page, client secret |
   | `INTERCOM_REPLY_TOKEN` | app `OpsAgent replying`: Configure > Authentication, access token |
   | `INTERCOM_MESSENGER_SECRET` | Intercom's Settings > Workspace > Security > Messenger: **Create new**, for the web |
   | `INTERCOM_REPLY_ADMIN_ID` | the script prints it; the trial does not need it |
   | `DATABASE_URL` | the trial does not need it |

   Do not make signed identity required (Intercom calls it enforcing Messenger Security) yet: it cannot be undone.

## Run it

```powershell
python trials/intercom/trial.py
```

It stops three times and says what to do:

1. It prints an address. In the app `OpsAgent reading`: **Configure > Webhooks**, paste it, choose the topics
   `conversation.user.created` and `conversation.user.replied`, save.
2. It opens a page with the chat window. Write one invented message there.
3. It asks for an answer typed by hand in Intercom's inbox.

The whole run takes about five minutes, because it also waits for Intercom to repeat a notice. The address changes at every
start, so step 1 is needed every time.

- **Only the calls**, without a tunnel, a notice or a question: `python trials/intercom/trial.py --only-calls`
- **Another tunnel**, when Cloudflare's does not work: start one for port 8765 and give its address, as in
  `python trials/intercom/trial.py --address https://example.ngrok-free.app`

## What it saves

Each run saves Intercom's answers in `last-run/`, which git ignores, with every text, name, address and number already
replaced: the real ones never reach the disk. The same number always gets the same replacement, so the files still fit
together. The ones worth keeping are in `examples/`, for the tests of later issues.

A replaced notice no longer fits its signature. A test that needs one signs the example itself, with a secret of its own.

Tests of the script, without network or keys: `uv run --with pytest pytest trials/intercom`
