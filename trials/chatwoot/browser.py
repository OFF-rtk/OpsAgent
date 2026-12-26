"""Opens the chat window in a real browser, writes there as a customer and waits for the reply. trial.py uses it.

It needs Playwright, which is not part of the project yet: README.md says how to get it.
"""

import html
import json
from collections.abc import Callable
from pathlib import Path

from playwright.sync_api import sync_playwright


def page(chatwoot: str, website_token: str, customer: dict[str, str]) -> str:
    """What the demo app will do later (issue 24): load the window and say who the customer is, with the proof."""
    # "<" would let a text end the script early.
    given = json.dumps({"url": chatwoot, "token": website_token, "customer": customer}).replace("<", "\\u003c")
    return f"""<!doctype html><meta charset="utf-8"><title>{html.escape("Demo Company")}</title>
<h1>Demo Company</h1><p>A page of the invented company, with Chatwoot's chat window.</p>
<script>
const given = {given};
window.chatwootSettings = {{ position: "right", locale: "en" }};
window.addEventListener("chatwoot:ready", () => {{
  const {{ identifier, ...rest }} = given.customer;
  window.$chatwoot.setUser(identifier, rest);
}});
const sdk = document.createElement("script");
sdk.src = given.url + "/packs/js/sdk.js";
sdk.onload = () => window.chatwootSDK.run({{ websiteToken: given.token, baseUrl: given.url }});
document.head.append(sdk);
</script>"""


def chat(address: str, message: str, answer: Callable[[], str], picture: Path) -> tuple[bool, str]:
    """`answer` waits for the notice, replies through the API, and returns the text of its reply."""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            tab = browser.new_page(viewport={"width": 900, "height": 760})
            tab.set_default_timeout(20_000)
            with tab.expect_response(lambda response: "contact/set_user" in response.url) as identified:
                tab.goto(address)
            if not identified.value.ok:
                return False, f"the customer's proof was refused: {identified.value.status}"
            tab.locator(".woot-widget-bubble").first.click()
            window = tab.frame_locator("#chatwoot_live_chat_widget")
            start = window.get_by_role("button", name="Start Conversation")
            box = window.locator("textarea")
            start.or_(box).first.wait_for()
            if start.is_visible():
                start.click()
            box.fill(message)
            box.press("Enter")
            window.get_by_text(message).first.wait_for()
            reply = answer()
            window.get_by_text(reply).first.wait_for()
            picture.parent.mkdir(parents=True, exist_ok=True)
            tab.screenshot(path=picture)
            return True, f"Chromium {browser.version}: message written, reply seen in the same window"
        finally:
            browser.close()


def inbox(chatwoot: str, email: str, password: str, conversation: str, texts: list[str], picture: Path) -> str:
    """Signs in as the staff member, as the developer does, and looks for the texts in one conversation."""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            tab = browser.new_page(viewport={"width": 1300, "height": 800})
            tab.set_default_timeout(20_000)
            tab.goto(f"{chatwoot}/app/login")
            if not tab.url.endswith("/app/login"):
                return f"no: Chatwoot shows {tab.url.removeprefix(chatwoot)} instead of its sign-in page"
            tab.locator("input[type=password]").fill(password)
            tab.locator("input").first.fill(email)
            tab.keyboard.press("Enter")
            tab.wait_for_url("**/accounts/**")
            tab.goto(chatwoot + conversation)
            for text in texts:
                tab.get_by_text(text).first.wait_for()
            tab.screenshot(path=picture)
            return "yes"
        finally:
            browser.close()
