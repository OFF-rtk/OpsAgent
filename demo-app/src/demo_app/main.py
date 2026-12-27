"""The first page of the invented company's app: choose a customer, and the helpdesk's chat window opens for them.

The server says who the customer is, with a proof that Chatwoot checks: a code made from the customer's number and a
secret that only this server has (D-100). There is no database and no login, because both people are invented.
"""

import hashlib
import hmac
import html
import json
import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

PAGE = Path(__file__).with_name("page.html").read_text(encoding="utf-8")


@dataclass(frozen=True)
class Customer:
    number: str  # what Chatwoot, and so OpsAgent, knows the customer by
    name: str
    email: str  # without one, Chatwoot asks the customer for it after their first message


CUSTOMERS = {
    "ana": Customer("1001", "Ana", "ana@example.com"),
    "ben": Customer("1002", "Ben", "ben@example.com"),
}


class SettingsError(Exception):
    """A setting is missing. The text names the setting and never shows a value."""


@dataclass(frozen=True)
class Settings:
    chatwoot_url: str
    website_token: str  # not secret: it is part of every page with the window
    identity_secret: str = field(repr=False)


def load_settings(environment: Mapping[str, str] = os.environ) -> Settings:
    def needed(name: str) -> str:
        value = environment.get(name, "").strip()
        if not value:
            raise SettingsError(f"{name} is missing or empty")
        return value

    return Settings(
        chatwoot_url=needed("CHATWOOT_URL").rstrip("/"),
        website_token=needed("CHATWOOT_WEBSITE_TOKEN"),
        identity_secret=needed("CHATWOOT_IDENTITY_SECRET"),
    )


def proof(secret: str, number: str) -> str:
    return hmac.new(secret.encode(), number.encode(), hashlib.sha256).hexdigest()


def render(content: str) -> str:
    links = " · ".join(f'<a href="/customers/{key}">{person.name}</a>' for key, person in CUSTOMERS.items())
    return PAGE.replace("{{links}}", links).replace("{{content}}", content)


def chat_window(settings: Settings, customer: Customer) -> str:
    given = {
        "url": settings.chatwoot_url,
        "websiteToken": settings.website_token,
        "identifier": customer.number,
        "user": {
            "name": customer.name,
            "email": customer.email,
            "identifier_hash": proof(settings.identity_secret, customer.number),
        },
    }
    # "<" would let a text end the script early.
    data = json.dumps(given).replace("<", "\\u003c")
    return f"""<p>You are signed in as <strong>{html.escape(customer.name)}</strong>. Open the chat window to write.</p>
<script type="application/json" id="chat">{data}</script>
<script>
const given = JSON.parse(document.getElementById("chat").textContent);
window.addEventListener("chatwoot:ready", () => window.$chatwoot.setUser(given.identifier, given.user));
const sdk = document.createElement("script");
sdk.src = given.url + "/packs/js/sdk.js";
sdk.onload = () => window.chatwootSDK.run({{ websiteToken: given.websiteToken, baseUrl: given.url }});
document.head.append(sdk);
</script>"""


def create_app(environment: Mapping[str, str] = os.environ) -> FastAPI:
    settings = load_settings(environment)
    # No generated API pages: this app has no API.
    app = FastAPI(openapi_url=None)

    @app.get("/", response_class=HTMLResponse)
    def choose() -> str:
        return render("<p>Choose the customer you want to be.</p>")

    @app.get("/customers/{key}", response_class=HTMLResponse)
    def signed_in(key: str) -> HTMLResponse:
        customer = CUSTOMERS.get(key)
        if customer is None:
            return HTMLResponse(render("<p>There is no such customer.</p>"), status_code=404)
        response = HTMLResponse(render(chat_window(settings, customer)), headers={"Cache-Control": "no-store"})
        # The chat window keeps a customer's session in these two cookies on our page. Expiring both on every load
        # ends the session before the window's script can read it. The proof then signs this customer in again, and
        # Chatwoot brings their conversation back.
        for name in ("cw_conversation", f"cw_user_{settings.website_token}"):
            response.delete_cookie(name)
        return response

    return app
