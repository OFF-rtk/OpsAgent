# Chatwoot, the helpdesk

Chatwoot plays the helpdesk of the invented company (D-097). It is another company's product, so it stays apart from
OpsAgent: own containers, own database. Only this computer can reach it.

It needs Docker, Python 3.12 or newer, and up to 3.6 GB of memory (about 1.1 GB in use).

## Start it

From the repository's main folder. The first time takes a few minutes, because it downloads about 1 GB:

```bash
python helpdesk/start.py
```

This starts Chatwoot, creates the invented company, and writes the keys into `.env`. It never shows a key and never changes
a value that is already in `.env`, so it is safe to run again.

Then open http://localhost:3000 and sign in as `sam@example.com`, the invented staff member. This shows the password:

```bash
grep CHATWOOT_STAFF_PASSWORD .env
```

## Stop it

```bash
docker compose --env-file .env -f helpdesk/compose.yaml stop
```

Its data stays. To start with an empty Chatwoot, remove the data **and** the old keys. This deletes every conversation in it:

```bash
docker compose --env-file .env -f helpdesk/compose.yaml down --volumes
sed -i '/^CHATWOOT_/d' .env
```

## What is in it

| Who | What for |
|---|---|
| Sam Staff (`sam@example.com`) | The staff member the developer plays; may change every setting |
| OpsAgent, a bot | Gets the notices, replies, writes notes, assigns |
| OpsAgent reader | A staff account whose key OpsAgent reads with. It could also write (D-100) |

What each name in `.env` means is in [`.env.example`](../.env.example). Chatwoot sends its notices to port 8000 of this
computer, at `/webhooks/chatwoot`, on Docker's own address (`172.17.0.1` on most computers). A program that listens only on
`127.0.0.1` does not get them, and one that listens on `0.0.0.0` can be reached from your whole network.

To start OpsAgent's API where Chatwoot finds it, from the repository's main folder:

```bash
docker compose up -d --wait database
cd backend
uv run --env-file ../.env alembic upgrade head
uv run --env-file ../.env uvicorn --factory opsagent.api:create_app --host 172.17.0.1 --port 8000
```
