# Sources for the design

Where a fact or a pattern comes from. **Checked** = the page was read on that date. **Known, not re-checked** = general
knowledge, no page read. **Our design** = we chose it; the decision says why.

## Chatwoot 4.21.0 (read 2026-12-25, tried 2026-12-25 and 27)

**Tried** = seen in a trial on the laptop; the full results are in [the record](../integrations/chatwoot.md). **Code** = read in Chatwoot's public source at that version.

| Fact | Status | Source |
|---|---|---|
| A notice is signed with HMAC-SHA256 over `<time>.<raw text>`, in `X-Chatwoot-Signature: sha256=...`, with the time in `X-Chatwoot-Timestamp` | Tried and code | [trigger.rb](https://github.com/chatwoot/chatwoot/blob/v4.21.0/lib/webhooks/trigger.rb) |
| The header `X-Chatwoot-Delivery` stays the same in a repeat, but the signature does not cover it | Tried and code | same file |
| Each try gives up after 5 seconds unless set otherwise | Code | same file |
| A bot's notice is repeated after 429 or 500, 3 tries in all. After any other answer, or none, it is not | Tried for 500, 429, 503, 401 and no answer; the rest is code | [webhook_job.rb](https://github.com/chatwoot/chatwoot/blob/v4.21.0/app/jobs/agent_bots/webhook_job.rb) |
| A general webhook is not repeated | Tried for 500, and code | trigger.rb |
| When a bot's notice fails for good, a waiting conversation is opened for the staff | Tried and code | trigger.rb |
| Message types: 0 customer, 1 outgoing (bot or staff, told apart by the sender), 2 activity, 3 automatic template | Tried and code | [message.rb](https://github.com/chatwoot/chatwoot/blob/v4.21.0/app/models/message.rb) |
| The bot's key replies, writes private notes, assigns and opens one conversation; listing messages, contacts, staff, inboxes and webhooks is refused | Tried | - |
| No read-only key was found; a staff account's key reads everything and can write | Tried for reading and replying | - |
| The reply code has no check for a repeated request | Code | [message_builder.rb](https://github.com/chatwoot/chatwoot/blob/v4.21.0/app/builders/messages/message_builder.rb) |
| A customer is proven with HMAC-SHA256 of their number; the inbox can require it. It has no end date | Tried and code | [hmac_strategy.rb](https://github.com/chatwoot/chatwoot/blob/v4.21.0/app/services/contact_identity/strategies/hmac_strategy.rb) |
| Notices to a private address need `SAFE_FETCH_ALLOW_PRIVATE_NETWORK=true` | Code; the trial ran with it set | `lib/safe_fetch.rb` |
| All of Chatwoot used about 1.1 GB with hardly any load; its documentation asks for a server with 4 GB | Tried; the 4 GB is from the page | [Requirements](https://developers.chatwoot.com/self-hosted/deployment/requirements.md) |

Intercom's facts, read 2026-12-23, are in this file's history; Intercom is no longer used (D-097).

## Tunnel

| Fact | Status | Source |
|---|---|---|
| Cloudflare's quick tunnel needs no account and gives a new random address at each start | From search results, 2026-12-23; the page itself was not read | [Quick tunnels](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/) |
| ngrok's free plan needs an account and gives one address that stays the same | Checked 2026-12-23 | [Free plan limits](https://ngrok.com/docs/pricing-limits/free-plan-limits) |

## Patterns

| Pattern | Status | Used in |
|---|---|---|
| Save the event and its job in one transaction (outbox) | Known, not re-checked | D-036, D-038 |
| Take a job with a time limit (lease); `FOR UPDATE SKIP LOCKED` in PostgreSQL | Known, not re-checked | D-092 |
| Compare signatures in constant time | Known, not re-checked | Plan, contracts |
| Read the conversation before sending, because the other side cannot recognise repeats | Our design | D-037, D-091 |

## Versions (looked up 2026-12-23)

Python 3.14.11 and PostgreSQL 18.7 ([endoflife.date](https://endoflife.date)); FastAPI 0.168.4, SQLAlchemy 2.1.10,
psycopg 3.3.10, import-linter 2.18, Pyright 1.1.414 ([PyPI](https://pypi.org)). The lock file holds the exact ones used.
