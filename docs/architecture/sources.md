# Sources for the design

Where a fact or a pattern comes from. **Checked** = the page was read on that date. **Known, not re-checked** = general
knowledge, no page read. **Our design** = we chose it; the decision says why.

## Intercom (all read 2026-12-23)

| Fact | Status | Source |
|---|---|---|
| A notice is signed with HMAC-SHA1 over the raw text, using the app's client secret, in the header `X-Hub-Signature: sha1=...` | Checked | [Webhook topics](https://developers.intercom.com/docs/references/webhooks/webhook-models) |
| We have 5 seconds to confirm. Otherwise Intercom sends once more after 1 minute, then marks the delivery as failed | Checked | same page |
| The order of notices is not guaranteed, and repeats can happen | Checked | [Webhook notifications](https://developers.intercom.com/docs/webhooks/webhook-notifications) |
| Errors for more than seven days suspend a private app's subscription; "Set live" resumes it | Checked | same page |
| The address must use HTTPS and answer a `HEAD` request when it is saved | Checked | [Set up webhooks](https://developers.intercom.com/docs/webhooks/setting-up-webhooks) |
| Topics for a customer's message: `conversation.user.created` and `conversation.user.replied` | Checked | Webhook topics |
| A reply can come from a teammate (`admin`) or a bot. No field recognises a repeated request | Checked: the request's fields list none | [Reply to a conversation](https://developers.intercom.com/docs/references/rest-api/api.intercom.io/conversations/replyconversation) |
| An internal note uses the same call; assigning has its own | Checked | same page, and [Manage a conversation](https://developers.intercom.com/docs/references/rest-api/api.intercom.io/conversations/manageconversation) |
| Reading and writing conversations are separate permissions | Checked for the list; **whether a private app can drop "write" is tried in issue 2** | [OAuth scopes](https://developers.intercom.com/docs/build-an-integration/learn-more/authentication/oauth-scopes) |
| A development workspace is free, in the US region, for development only, sends no email and holds 20 contacts | Checked | [Set up a workspace](https://developers.intercom.com/docs/build-an-integration/getting-started) |
| A signed-in customer is proven with a signed token (JWT) that our server makes; `user_id` is required. Requiring it cannot be undone on the web | Checked | [Messenger and JWTs](https://www.intercom.com/help/en/articles/10589769-authenticating-users-in-the-messenger-with-json-web-tokens-jwts) |
| A repeated notice keeps its number (`id`) | **Not stated** by the docs; tried in issue 2. The reply rule (D-091) holds either way | - |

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
