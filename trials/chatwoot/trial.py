"""Tries Chatwoot for real and says what came back. How to run it: README.md, next to this file.

It uses the keys that helpdesk/start.py wrote into `.env`, and never prints or saves them. Everything it saves has its
texts, names, addresses and numbers replaced first, because this repository is public.
"""

import hashlib
import hmac
import json
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PATH = "/webhooks/chatwoot"
PORT = 8000  # OpsAgent's own port: Chatwoot sends its notices there, so the trial takes OpsAgent's place
SECRETS = [
    "CHATWOOT_READER_TOKEN",
    "CHATWOOT_BOT_TOKEN",
    "CHATWOOT_BOT_SECRET",
    "CHATWOOT_IDENTITY_SECRET",
    "CHATWOOT_SECRET_KEY_BASE",
    "CHATWOOT_STAFF_PASSWORD",
]
NEEDED = ["CHATWOOT_URL", "CHATWOOT_ACCOUNT_ID", "CHATWOOT_WEBSITE_TOKEN", *SECRETS]


# --- Replacing: what we save must hold nothing real -------------------------------------------------------------------

# Under these names stands one of Chatwoot's own words (`incoming`, `Channel::WebWidget`), which the examples need. A
# value that is not one plain word is replaced here too.
WORDS = {
    "event",
    "type",
    "message_type",
    "content_type",
    "status",
    "channel",
    "channel_type",
    "sender_type",
    "assignee_type",
    "availability_status",
    "priority",
    "role",
}
WORD = re.compile(r"[a-z]+(_[a-z]+)*|Channel::[A-Z][A-Za-z]+|AgentBot|User|Contact")
TIME = re.compile(r"\d{4}-\d\d-\d\dT[\d:.]+Z|\d{4}-\d\d-\d\d \d\d:\d\d:\d\d UTC")
REPLACED = re.compile(r"|Replaced text \d+|person\d+@example\.com|https://example\.com/\d+|192\.0\.2\.1|id-9\d{6}")


def is_number_of_something(name: str) -> bool:
    return name in {"id", "uuid", "identifier"} or name.endswith(("_id", "_ids"))


def is_time(name: str) -> bool:
    return name.endswith(("_at", "_since", "timestamp"))


class Replacer:
    """Replaces content and keeps the shape. The same number always gets the same replacement."""

    def __init__(self):
        self.seen: dict[str, int] = {}

    def count(self, value) -> int:
        return self.seen.setdefault(str(value), len(self.seen) + 1)

    def __call__(self, value, name: str = ""):
        if isinstance(value, dict):
            return {} if name == "custom_attributes" else {key: self(item, key) for key, item in value.items()}
        if isinstance(value, list):
            return [self(item, name) for item in value]
        if value is None or isinstance(value, bool) or value in (0, ""):
            return value
        if is_number_of_something(name):
            number = 9_000_000 + self.count(value)
            return number if isinstance(value, int) else f"id-{number}"
        if isinstance(value, float):
            return value if is_time(name) else 0.0
        if (
            isinstance(value, int)
            or (name in WORDS and WORD.fullmatch(value))
            or (is_time(name) and TIME.fullmatch(value))
        ):
            return value
        if name.endswith("ip"):
            return "192.0.2.1"
        if "://" in value and " " not in value:
            return f"https://example.com/{self.count(value)}"
        if "@" in value and " " not in value:
            return f"person{self.count(value)}@example.com"
        return f"Replaced text {self.count(value)}"


def leftovers(value, name: str = "") -> list[str]:
    """Texts that are neither Chatwoot's own words nor replacements. A saved example must have none."""
    if isinstance(value, dict):
        return [found for key, item in value.items() for found in leftovers(item, key)]
    if isinstance(value, list):
        return [found for item in value for found in leftovers(item, name)]
    if (
        not isinstance(value, str)
        or REPLACED.fullmatch(value)
        or (name in WORDS and WORD.fullmatch(value))
        or (is_time(name) and TIME.fullmatch(value))
    ):
        return []
    return [value]


class Output:
    """The only way out of this script, to the screen and to files. No key gets past it."""

    def __init__(self, keys: list[str], folder: Path):
        self.keys = keys
        self.folder = folder
        self.replace = Replacer()

    def say(self, text: str = ""):
        for key in self.keys:
            text = text.replace(key, "[key]")
        print(text, flush=True)

    def save(self, name: str, value, replaced: bool = False):
        text = json.dumps(value if replaced else self.replace(value), indent=2) + "\n"
        if any(key in text for key in self.keys):
            raise RuntimeError(f"Stopped: {name} would have held a key. Nothing was saved.")
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / f"{name}.json").write_text(text, encoding="utf-8")


# --- Receiving notices ------------------------------------------------------------------------------------------------


def signature_is_good(raw: bytes, time: str | None, signature: str | None, secret: str) -> bool:
    """Chatwoot signs the time and the exact bytes it sends: HMAC-SHA256 over `<time>.<bytes>`, as `sha256=<hex>`."""
    expected = "sha256=" + hmac.new(secret.encode(), (time or "").encode() + b"." + raw, hashlib.sha256).hexdigest()
    return bool(time) and hmac.compare_digest(expected.encode(), (signature or "").encode())


class Listener:
    """Stands where OpsAgent will be. `answers` says which status a message with that text gets; 0 is no answer."""

    def __init__(self, address: str, secret: str):
        self.notices: list[dict] = []
        self.answers: dict[str, int] = {}
        listener = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                raw = self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 5_000_000))
                signed_at, signature = (
                    self.headers.get("X-Chatwoot-Timestamp"),
                    self.headers.get("X-Chatwoot-Signature"),
                )
                body = json.loads(raw)
                status = listener.answers.get(body.get("content") or "", 200)
                listener.notices.append(
                    {
                        "body": body,
                        "good": signature_is_good(raw, signed_at, signature, secret),
                        "good when changed": signature_is_good(raw + b" ", signed_at, signature, secret),
                        "signed at": signed_at,
                        "signature": signature,
                        "delivery": self.headers.get("X-Chatwoot-Delivery"),
                        "arrived": time.time(),
                    }
                )
                if not status:
                    self.close_connection = True
                    return
                self.send_response(status)
                self.send_header("Content-Length", "0")
                self.end_headers()

        self.server = ThreadingHTTPServer((address, PORT), Handler)
        threading.Thread(target=self.server.serve_forever, args=(0.05,), daemon=True).start()

    def about(self, text: str) -> list[dict]:
        return [
            notice
            for notice in self.notices
            if notice["body"].get("event") == "message_created" and notice["body"].get("content") == text
        ]

    def stop(self):
        self.server.shutdown()
        self.server.server_close()


def wait_for(find: Callable, seconds: float = 20):
    """What `find` returns, as soon as it is something; None when the time is up."""
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if found := find():
            return found
        time.sleep(0.1)
    return None


# --- Talking to Chatwoot ----------------------------------------------------------------------------------------------


class Chatwoot:
    def __init__(self, settings: dict[str, str]):
        self.settings = settings
        self.account = f"/api/v1/accounts/{settings['CHATWOOT_ACCOUNT_ID']}"

    def call(self, method: str, path: str, body=None, **headers: str) -> tuple[int, dict]:
        request = urllib.request.Request(
            self.settings["CHATWOOT_URL"] + path,
            method=method,
            data=None if body is None else json.dumps(body).encode(),
            headers={"Content-Type": "application/json", **headers},
        )
        try:
            with urllib.request.urlopen(request, timeout=20) as answer:
                status, raw = answer.status, answer.read()
        except urllib.error.HTTPError as error:
            status, raw = error.code, error.read()
        try:
            return status, json.loads(raw)
        except ValueError:
            return status, {}

    def staff_side(self, key: str, method: str, path: str, body=None) -> tuple[int, dict]:
        """`key` is READER or BOT."""
        return self.call(method, self.account + path, body, api_access_token=self.settings[f"CHATWOOT_{key}_TOKEN"])

    def window(self, method: str, path: str, body=None, token: str = "") -> tuple[int, dict]:
        """The calls Chatwoot's own chat window makes."""
        path = f"/api/v1/widget/{path}?website_token={self.settings['CHATWOOT_WEBSITE_TOKEN']}"
        return self.call(method, path, body, **({"X-Auth-Token": token} if token else {}))

    def proof(self, identifier: str) -> str:
        """What the demo app's server will make: it shows that we, and not the browser, say who the customer is."""
        secret = self.settings["CHATWOOT_IDENTITY_SECRET"].encode()
        return hmac.new(secret, identifier.encode(), hashlib.sha256).hexdigest()


class Customer:
    """An invented customer who writes through the chat window's own calls, without a browser."""

    def __init__(self, chatwoot: Chatwoot, identifier: str, name: str, email: str = ""):
        self.chatwoot, self.identifier = chatwoot, identifier
        self.token = chatwoot.window("POST", "config", {})[1]["website_channel_config"]["auth_token"]
        self.who = {"identifier": identifier, "name": name} | ({"email": email} if email else {})

    def sign_in(self, proof: str | None) -> int:
        who = self.who | ({"identifier_hash": proof} if proof else {})
        status, body = self.chatwoot.window("PATCH", "contact/set_user", who, self.token)
        self.token = body.get("widget_auth_token") or self.token
        return status

    def write(self, text: str) -> int:
        message = {"content": text, "timestamp": str(int(time.time())), "referer_url": "http://localhost/"}
        return self.chatwoot.window("POST", "messages", {"message": message}, self.token)[0]

    def sees(self) -> list[str]:
        return [
            message.get("content")
            for message in self.chatwoot.window("GET", "messages", token=self.token)[1].get("payload", [])
        ]


# --- The trial --------------------------------------------------------------------------------------------------------


class Trial:
    def __init__(self, settings: dict[str, str], out: Output, listener_address: str):
        self.chatwoot, self.out, self.listener_address = Chatwoot(settings), out, listener_address
        self.listener = Listener(listener_address, settings["CHATWOOT_BOT_SECRET"])
        self.run = time.strftime("%H%M%S")  # makes the texts and customers of each run its own
        self.results: dict = {"date": date.today().isoformat(), "abilities": {}, "answers": {}}

    def ability(self, name: str, worked: bool, came_back: str):
        self.results["abilities"][name] = {"result": "worked" if worked else "did not work", "came back": came_back}
        self.out.say(f"{'worked      ' if worked else 'did not work'}  {name}: {came_back}")

    def answer(self, question: str, answer):
        self.results["answers"][question] = answer
        self.out.say(f"answer        {question}: {answer if isinstance(answer, str) else json.dumps(answer)}")

    def customer(self, name: str, email: str = "") -> Customer:
        person = Customer(self.chatwoot, f"{name.lower()}-{self.run}", name, email)
        if (status := person.sign_in(self.chatwoot.proof(person.identifier))) != 200:
            raise SystemExit(f"Chatwoot refused a customer with the right proof: {status}")
        return person

    def messages(self, conversation: int) -> list[dict]:
        return self.chatwoot.staff_side("READER", "GET", f"/conversations/{conversation}/messages")[1].get(
            "payload", []
        )

    def abilities(self) -> None:
        call, save = self.chatwoot.staff_side, self.out.save
        stranger = Customer(self.chatwoot, f"eve-{self.run}", "Eve")
        self.answer(
            "a customer without proof, and with a wrong one", [stranger.sign_in(None), stranger.sign_in("0" * 64)]
        )

        ana, ben = self.customer("Ana"), self.customer("Ben", f"ben-{self.run}@example.com")
        question, other = f"Question of Ana {self.run}", f"Question of Ben {self.run}"
        ana.write(question)
        ben.write(other)
        found = wait_for(lambda: self.listener.about(question))
        if not found or not wait_for(lambda: self.listener.about(other)):
            self.ability("signed notice", False, "no notice arrived within 20 seconds")
            raise SystemExit("Nothing else can be tried without a notice.")
        notice = found[0]
        self.ability(
            "signed notice",
            notice["good"] and not notice["good when changed"],
            f"signature fits: {notice['good']}; after a change to the text: {notice['good when changed']}",
        )
        save("notice-customer-message", notice["body"])
        sender = notice["body"]["sender"]
        self.answer(
            "the signed-in customer's number comes back as sender.identifier",
            "yes" if sender.get("identifier") == ana.identifier else "no",
        )
        conversation = notice["body"]["conversation"]["id"]
        bens = self.listener.about(other)[0]["body"]["conversation"]["id"]
        path = f"/conversations/{conversation}"

        status, body = call("READER", "GET", f"{path}/messages")
        self.ability(
            "read",
            status == 200 and question in [m["content"] for m in body["payload"]],
            f"{status}, {len(body.get('payload', []))} messages",
        )
        status, refused = call("BOT", "GET", f"{path}/messages")
        self.answer("the bot's key lists messages", str(status))
        save("refused", {"status": status, "body": refused})

        reply = f"Reply of OpsAgent {self.run}"
        status, body = call("BOT", "POST", f"{path}/messages", {"content": reply, "message_type": "outgoing"})
        save("reply", body)
        self.ability(
            "reply",
            status == 200 and reply in ana.sees() and reply not in ben.sees(),
            f"{status}, sender.type {(body.get('sender') or {}).get('type')}; seen by this customer only",
        )

        note = f"Note of OpsAgent {self.run}"
        status, body = call("BOT", "POST", f"{path}/messages", {"content": note, "private": True})
        save("private-note", body)
        in_inbox = any(m["content"] == note and m["private"] for m in self.messages(conversation))
        self.ability(
            "private note",
            status == 200 and in_inbox and note not in ana.sees(),
            f"{status}, private {body.get('private')}; the customer does not see it",
        )

        staff = next(a["id"] for a in call("READER", "GET", "/agents")[1] if a["email"] == "sam@example.com")
        status, body = call("BOT", "POST", f"{path}/assignments", {"assignee_id": staff})
        save("assignment", body)
        now = call("READER", "GET", path)[1]["meta"].get("assignee") or {}
        self.ability("assign", status == 200 and now.get("id") == staff, f"{status}, the conversation is Sam's")

        self.in_the_inbox = (f"/app/accounts/{self.chatwoot.settings['CHATWOOT_ACCOUNT_ID']}{path}", [reply, note])

        as_staff = f"Written with the reader's key {self.run}"
        status, body = call("READER", "POST", f"/conversations/{bens}/messages", {"content": as_staff})
        self.ability(
            "read-only key",
            status in (401, 403),
            f"a reply with the reader's key: {status}, sender.type {(body.get('sender') or {}).get('type')}",
        )

        everything = self.messages(conversation)
        save("conversation-messages", {"payload": everything})
        self.answer("messages of a customer without an email address", self.kinds(everything))
        self.answer("messages of a customer with an email address", self.kinds(self.messages(bens)))
        own = wait_for(lambda: self.listener.about(reply))
        automatic = [n for n in self.listener.notices if n["body"].get("message_type") == "template"]
        if own:
            save("notice-own-reply", own[0]["body"])
        if automatic:
            save("notice-automatic-message", automatic[0]["body"])
        self.answer("our own reply and automatic messages also send a notice", [bool(own), bool(automatic)])

    @staticmethod
    def kinds(messages: list[dict]) -> list[str]:
        """Chatwoot's numbers: 0 from the customer, 1 to the customer, 2 something happened, 3 automatic text."""
        return [
            f"{m['message_type']} {m['content_type']} by {(m.get('sender') or {}).get('type')}"
            + (" private" if m["private"] else "")
            for m in messages
        ]

    def repeats(self) -> None:
        """Several customers at once, each with a message that the listener treats badly in its own way."""
        cases = {500: "500", 429: "429", 503: "503", 401: "401", 0: "no answer"}
        texts = {status: f"Please answer {name} {self.run}" for status, name in cases.items()}
        self.listener.answers |= {text: status for status, text in texts.items()}
        for status in cases:
            self.customer(f"Case{status}").write(texts[status])
        self.out.say("              waiting for repeats, 30 seconds")
        time.sleep(30)
        counts = {}
        for status, name in cases.items():
            seen = self.listener.about(texts[status])
            gaps = [
                round(later["arrived"] - earlier["arrived"], 1) for earlier, later in zip(seen, seen[1:], strict=False)
            ]
            counts[name] = {"times": len(seen), "seconds between": gaps}
        self.answer("how often a notice arrives after each answer", counts)
        same = self.listener.about(texts[500])
        self.answer(
            "same in every repeat",
            {
                "message number": len({n["body"]["id"] for n in same}) == 1,
                "whole text": len({json.dumps(n["body"]) for n in same}) == 1,
                "X-Chatwoot-Delivery": len({n["delivery"] for n in same}) == 1,
                "time": len({n["signed at"] for n in same}) == 1,
                "signature": len({n["signature"] for n in same}) == 1,
            },
        )
        conversation = same[0]["body"]["conversation"]["id"]
        self.answer(
            "status before and after the last try fails",
            [
                same[0]["body"]["conversation"]["status"],
                self.chatwoot.staff_side("READER", "GET", f"/conversations/{conversation}")[1]["status"],
            ],
        )

    def nobody_there(self) -> None:
        text = f"Nobody listens {self.run}"
        customer = self.customer("Dan")
        self.listener.stop()
        customer.write(text)
        time.sleep(3)
        self.listener = Listener(self.listener_address, self.chatwoot.settings["CHATWOOT_BOT_SECRET"])
        time.sleep(15)
        self.answer("a notice sent while nothing listens arrives later", "yes" if self.listener.about(text) else "no")

    def in_a_browser(self) -> None:
        name = "chat window in a browser"
        try:
            import browser
        except ModuleNotFoundError as missing:
            if missing.name != "playwright":
                raise
            self.out.say(f"NOT RUN       {name}: Playwright is not installed, see README.md")
            return
        cara, message, reply = (
            f"cara-{self.run}",
            f"Hello from a browser {self.run}",
            f"Reply in the browser {self.run}",
        )
        who = {
            "identifier": cara,
            "identifier_hash": self.chatwoot.proof(cara),
            "name": "Cara",
            "email": f"{cara}@example.com",
        }
        settings = self.chatwoot.settings
        content = browser.page(settings["CHATWOOT_URL"], settings["CHATWOOT_WEBSITE_TOKEN"], who).encode()

        class Page(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)

        def answer() -> str:
            notice = wait_for(lambda: self.listener.about(message))
            if not notice:
                raise RuntimeError("no notice about the message from the browser")
            conversation = notice[0]["body"]["conversation"]["id"]
            self.chatwoot.staff_side("BOT", "POST", f"/conversations/{conversation}/messages", {"content": reply})
            return reply

        server = ThreadingHTTPServer(("127.0.0.1", 0), Page)
        threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True).start()
        try:
            worked, came_back = browser.chat(
                f"http://localhost:{server.server_port}/", message, answer, self.out.folder / "chat-window.png"
            )
        except Exception as error:  # whatever a browser can throw: the rest of the trial still counts
            worked, came_back = False, f"{type(error).__name__}: {str(error).splitlines()[0]}"
        finally:
            server.shutdown()
        self.ability(name, worked, came_back)
        try:
            seen = browser.inbox(
                settings["CHATWOOT_URL"],
                "sam@example.com",
                settings["CHATWOOT_STAFF_PASSWORD"],
                *self.in_the_inbox,
                self.out.folder / "inbox.png",
            )
        except Exception as error:
            seen = f"no: {type(error).__name__}: {str(error).splitlines()[0]}"
        self.answer("the staff member signs in and sees the reply and the note in the inbox", seen)


def other_addresses_that_answer(port: int = 3000) -> list[str]:
    """This computer's own addresses, except localhost, where something answers on Chatwoot's port."""
    addresses = subprocess.run(["hostname", "-I"], capture_output=True, text=True, check=True).stdout.split()
    answering = []
    for address in addresses:
        try:
            socket.create_connection((address, port), timeout=2).close()
            answering.append(address)
        except OSError:
            pass
    return answering


def memory() -> dict[str, str]:
    names = subprocess.run(
        ["docker", "ps", "--quiet", "--filter", "label=com.docker.compose.project=opsagent-helpdesk"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    lines = subprocess.run(
        ["docker", "stats", "--no-stream", "--format", "{{.Name}} {{.MemUsage}}", *names],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    return dict(line.split(" ", 1) for line in lines)


def main() -> int:
    sys.path.insert(0, str(ROOT / "helpdesk"))
    from start import ENV, read_env

    settings = read_env(ENV)
    if missing := [name for name in NEEDED if not settings.get(name)]:
        raise SystemExit(f"Missing in {ENV}: {', '.join(missing)}. Run `python helpdesk/start.py` first.")
    out = Output([settings[name] for name in SECRETS], HERE / "last-run")
    # Docker's own address on this computer: Chatwoot's containers reach it, other computers do not.
    bridge = subprocess.run(
        ["docker", "network", "inspect", "bridge", "--format", "{{(index .IPAM.Config 0).Gateway}}"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    try:
        trial = Trial(settings, out, bridge)
    except OSError:
        raise SystemExit(f"Port {PORT} on {bridge} is taken. Stop OpsAgent's API while the trial runs.") from None
    try:
        trial.abilities()
        trial.in_a_browser()
        trial.repeats()
        trial.nobody_there()
        trial.answer(
            "every notice was signed correctly", "yes" if all(n["good"] for n in trial.listener.notices) else "no"
        )
        trial.answer("other addresses of this computer where Chatwoot answers", other_addresses_that_answer())
        trial.answer("memory", memory())
    finally:
        trial.listener.stop()
        out.save("results", trial.results, replaced=True)
    out.say(f"\nSaved in {out.folder}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
