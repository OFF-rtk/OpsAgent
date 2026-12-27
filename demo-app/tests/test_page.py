"""The page with the chat window, as one of two invented customers (FR-011)."""

import hashlib
import hmac
import json
import logging
import os
import re
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from http.cookies import SimpleCookie
from typing import Any

import pytest
from conftest import SETTINGS
from fastapi.testclient import TestClient

SECRET = SETTINGS["CHATWOOT_IDENTITY_SECRET"]
CUSTOMERS = {"ana": ("1001", "Ana"), "ben": ("1002", "Ben")}
# The two cookies in which Chatwoot's chat window keeps a customer's session on our page.
CHAT_COOKIES = ["cw_conversation", "cw_user_website-token-1"]


def proof(identifier: str) -> str:
    return hmac.new(SECRET.encode(), identifier.encode(), hashlib.sha256).hexdigest()


def given(page: str) -> dict[str, Any]:
    """What the server hands to the page's script."""
    found = re.search(r'<script type="application/json" id="chat">(.*?)</script>', page, re.S)
    assert found, "the page carries nothing for the chat window"
    return json.loads(found[1])


def test_the_first_page_offers_both_customers_and_no_chat_window(client: TestClient):
    page = client.get("/")
    assert page.status_code == 200
    assert 'href="/customers/ana"' in page.text and 'href="/customers/ben"' in page.text
    assert 'id="chat"' not in page.text
    assert not any(proof(number) in page.text for number, _ in CUSTOMERS.values())


@pytest.mark.parametrize("key", CUSTOMERS)
def test_a_customers_page_carries_a_proof_that_fits_only_them(client: TestClient, key: str):
    number, name = CUSTOMERS[key]
    page = client.get(f"/customers/{key}")
    assert page.status_code == 200
    assert given(page.text) == {
        "url": "http://helpdesk.example:3000",
        "websiteToken": "website-token-1",
        "identifier": number,
        "user": {"name": name, "email": f"{key}@example.com", "identifier_hash": proof(number)},
    }
    others = [proof(other) for other, _ in CUSTOMERS.values() if other != number]
    assert not any(other in page.text for other in others)


@pytest.mark.parametrize("key", CUSTOMERS)
def test_each_page_says_who_you_are_and_how_to_switch(client: TestClient, key: str):
    page = client.get(f"/customers/{key}").text
    assert f"signed in as <strong>{CUSTOMERS[key][1]}</strong>" in page
    assert 'href="/customers/ana"' in page and 'href="/customers/ben"' in page


@pytest.mark.parametrize("key", ["cara", "Ana", "1001", "ana%3Cscript%3E"])
def test_a_customer_who_does_not_exist_is_refused(client: TestClient, key: str):
    page = client.get(f"/customers/{key}")
    assert page.status_code == 404
    assert 'id="chat"' not in page.text and "sdk.js" not in page.text
    assert not any(proof(number) in page.text for number, _ in CUSTOMERS.values())


@pytest.mark.parametrize("key", CUSTOMERS)
def test_a_customers_page_ends_the_chat_session_before_its_script_runs(client: TestClient, key: str):
    """The headers arrive before the page, so the window cannot start with the customer before."""
    response = client.get(f"/customers/{key}", headers={"cookie": "cw_conversation=someone-elses"})
    expired: dict[str, tuple[str, str]] = {}
    for header in response.headers.get_list("set-cookie"):
        for name, cookie in SimpleCookie(header).items():
            expired[name] = (cookie["max-age"], cookie["path"])
    assert expired == {name: ("0", "/") for name in CHAT_COOKIES}
    # A copy kept by the browser would skip the headers above.
    assert response.headers["cache-control"] == "no-store"


@pytest.mark.parametrize("path", ["/", "/customers/ana", "/customers/ben", "/customers/cara", "/openapi.json"])
def test_the_secret_is_in_no_answer(client: TestClient, path: str, caplog: pytest.LogCaptureFixture):
    with caplog.at_level(logging.DEBUG):
        response = client.get(path)
    assert SECRET not in response.text
    assert SECRET not in str(response.headers)
    assert SECRET not in caplog.text


def test_the_running_app_does_not_log_the_secret():
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    command = [sys.executable, "-m", "uvicorn", "--factory", "demo_app.main:create_app", "--port", str(port)]
    command += ["--log-level", "trace"]
    server = subprocess.Popen(
        command, env=dict(os.environ) | SETTINGS, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    try:
        answered: list[int] = []
        for path in ["/customers/ana", "/customers/cara"]:
            deadline = time.monotonic() + 20
            while True:
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as response:
                        answered.append(response.status)
                    break
                except urllib.error.HTTPError as error:
                    answered.append(error.code)
                    break
                except OSError:
                    assert time.monotonic() < deadline and server.poll() is None, "the app did not answer"
                    time.sleep(0.1)
    finally:
        server.terminate()
        output, _ = server.communicate(timeout=20)
    assert answered == [200, 404]
    assert "/customers/ana" in output, "the log was not captured"
    assert SECRET not in output
