# Demo app

The invented company's app. For now one page: choose Ana or Ben, and Chatwoot's chat window opens for that person. It is
another company's system, so it is a project of its own and never imports OpsAgent's code (D-094).

## Start it

Start Chatwoot first ([helpdesk/README.md](../helpdesk/README.md)), which writes the keys into `.env`. Then, from the
repository's main folder:

```bash
cd demo-app
uv run --env-file ../.env uvicorn --factory demo_app.main:create_app --port 8001
```

Open http://localhost:8001. Only this computer can reach it. Stop it with Ctrl+C. It reads three settings and refuses to
start without one: `CHATWOOT_URL`, `CHATWOOT_WEBSITE_TOKEN` and `CHATWOOT_IDENTITY_SECRET` (what they are:
[`.env.example`](../.env.example)). `--env-file` hands it the whole file; with containers it will get these three only.

## Switching the customer

Chatwoot's chat window keeps a customer's session in two cookies on this app's page: `cw_conversation` and
`cw_user_<website token>`. The server expires both each time it sends a customer's page, so the window starts empty and
then signs the new customer in with their proof. Chatwoot brings that customer's conversation back.

These names are Chatwoot's own (version 4.21.0). After a new version, try two customers one after the other in one
browser again.

## Tests

No Chatwoot, key or network needed:

```bash
cd demo-app && uv run pytest
```
