"""Tries Intercom for real and writes down what came back. How to run it: README.md, next to this file.

It uses the workspace's keys from `.env`, and never prints or saves them. Everything it saves has its texts, names,
addresses and numbers replaced first, because this repository is public.
"""
import argparse
import base64
import hashlib
import hmac
import json
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import NamedTuple

API = "https://api.intercom.io"
API_VERSION = "2.19"
PATH = "/webhooks/intercom"
PORT = 8765
TUNNEL_IMAGE = "cloudflare/cloudflared:latest"
TUNNEL_NAME = "opsagent-intercom-trial"
NEEDED = ["INTERCOM_APP_ID", "INTERCOM_READ_TOKEN", "INTERCOM_REPLY_TOKEN", "INTERCOM_CLIENT_SECRET",
          "INTERCOM_MESSENGER_SECRET"]
CUSTOMER = {"user", "lead", "contact"}


# --- Settings -------------------------------------------------------------------------------------------------------

def load_settings(start: Path) -> dict[str, str]:
    """Reads the nearest `.env` in this folder or one above, so it also works from a worktree."""
    start = Path(start).resolve()
    found: dict[str, str] = {}
    env = next((folder / ".env" for folder in [start, *start.parents] if (folder / ".env").is_file()), None)
    if env:
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            name, equals, value = line.partition("=")
            if equals and not name.lstrip().startswith("#"):
                found[name.strip()] = value.strip().strip("\"'")
    missing = [name for name in NEEDED if not found.get(name)]
    if missing:
        raise SystemExit(f"Missing in {env or 'a .env file (none found)'}: {', '.join(missing)}")
    return {name: found[name] for name in NEEDED}


# --- Replacing: what we save must hold nothing real -------------------------------------------------------------------

# Under these names stands one of Intercom's own words (`comment`, `admin`), which the examples need. A value that is
# not one plain word is replaced here too.
WORDS = {"type", "part_type", "topic", "state", "delivered_as", "priority", "role", "message_type", "code",
         "required_permissions"}
WORD = re.compile(r"[a-z]+([_.][a-z]+)*")
REPLACED = re.compile(r"|(<p>)?Replaced text \d+(</p>)?|person\d+@example\.com|https://example\.com/\d+|192\.0\.2\.1"
                      r"|(notif_|id-)?9\d{6}|0")


def is_number_of_something(name: str) -> bool:
    return name in {"id", "id_code", "uuid", "app_package_code"} or name.endswith(("_id", "_ids"))


class Replacer:
    """Replaces content and keeps the shape. The same number always gets the same replacement, also as text."""

    def __init__(self):
        self.seen: dict[str, int] = {}

    def count(self, value) -> int:
        return self.seen.setdefault(str(value), len(self.seen) + 1)

    def __call__(self, value, name: str = ""):
        if isinstance(value, dict):
            return {} if name == "custom_attributes" else {key: self(item, key) for key, item in value.items()}
        if isinstance(value, list):
            return [self(item, name) for item in value]
        if value is None or isinstance(value, bool) or value in (0, "0", ""):
            return value
        if isinstance(value, float):
            return 0.0
        if is_number_of_something(name):
            number = 9_000_000 + self.count(value)
            if isinstance(value, int):
                return number
            return ("" if value.isdigit() else "notif_" if value.startswith("notif_") else "id-") + str(number)
        if isinstance(value, int) or (name in WORDS and WORD.fullmatch(value)):
            return value
        if name.endswith("_ip"):
            return "192.0.2.1"
        if "://" in value and " " not in value:
            return f"https://example.com/{self.count(value)}"
        if "@" in value and " " not in value:
            return f"person{self.count(value)}@example.com"
        text = f"Replaced text {self.count(value)}"
        return f"<p>{text}</p>" if value.startswith("<") else text


def leftovers(value, name: str = "") -> list[str]:
    """Texts that are neither Intercom's own words nor replacements. A saved example must have none."""
    if isinstance(value, dict):
        return [found for key, item in value.items() for found in leftovers(item, key)]
    if isinstance(value, list):
        return [found for item in value for found in leftovers(item, name)]
    if not isinstance(value, str) or REPLACED.fullmatch(value) or (name in WORDS and WORD.fullmatch(value)):
        return []
    return [value]


class Output:
    """The only way out of this script, to the screen and to files. No key gets past it."""

    def __init__(self, settings: dict[str, str], folder: Path):
        self.keys = [value for name, value in settings.items() if name != "INTERCOM_APP_ID"]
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

def signature_is_good(raw: bytes, signature: str | None, secret: str) -> bool:
    """Intercom signs the exact bytes it sends: HMAC-SHA1 with the app's client secret, as `sha1=<hex>`."""
    expected = "sha1=" + hmac.new(secret.encode(), raw, hashlib.sha1).hexdigest()
    return hmac.compare_digest(expected.encode(), (signature or "").encode())


def serve(handler, port: int = 0) -> tuple[ThreadingHTTPServer, int]:
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True).start()
    return server, server.server_port


class QuietHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def answer(self, status: int, body: bytes = b""):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class Listener:
    """The address Intercom calls. It can refuse one notice on purpose, to see how Intercom repeats it."""

    def __init__(self, secret: str, port: int = 0):
        self.notices: list[dict] = []
        self.forged = 0
        self.checks = 0
        self.refuse_next = False
        self.refused: dict | None = None
        listener = self

        class Handler(QuietHandler):
            def do_HEAD(self):
                listener.checks += self.path == PATH
                self.answer(200 if self.path == PATH else 404)

            def do_POST(self):
                raw = self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 5_000_000))
                if self.path != PATH:
                    return self.answer(404)
                if not signature_is_good(raw, self.headers.get("X-Hub-Signature"), secret):
                    listener.forged += 1
                    return self.answer(401)
                notice = json.loads(raw)
                if listener.refuse_next:
                    listener.refuse_next, listener.refused = False, notice
                    return self.answer(503)
                listener.notices.append(notice)
                self.answer(200)

        self.server, self.port = serve(Handler, port)

    def stop(self):
        self.server.shutdown()
        self.server.server_close()


def about(notice: dict) -> tuple:
    """What a notice is about, whatever its number: a repeat is about the same thing."""
    return notice.get("topic"), (notice.get("data", {}).get("item") or {}).get("id")


def docker_tunnel(port: int):
    """Cloudflare's quick tunnel (D-095): a temporary public address for one local port, without an account."""
    process = subprocess.Popen(
        ["docker", "run", "--rm", "--name", TUNNEL_NAME, TUNNEL_IMAGE, "tunnel", "--no-autoupdate",
         "--url", f"http://host.docker.internal:{port}"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")

    def stop():
        subprocess.run(["docker", "stop", TUNNEL_NAME], capture_output=True, check=False)
        process.wait(timeout=30)

    lines, address = [], None
    ready = threading.Event()

    def read():
        nonlocal address
        for line in process.stdout:
            lines.append(line)
            found = re.search(r"https://[a-z0-9]+(-[a-z0-9]+)+\.trycloudflare\.com", line)
            address = address or (found and found.group())
            if address and "Registered tunnel connection" in line:
                ready.set()
        ready.set()

    threading.Thread(target=read, daemon=True).start()
    ready.wait(120)
    if not address or process.poll() is not None:
        stop()
        raise SystemExit("The tunnel did not start. Is Docker Desktop running?\n" + "".join(lines[-5:]))
    return address, stop


# --- The chat window --------------------------------------------------------------------------------------------------

def signed_customer(user_id: str, secret: str) -> str:
    """A JWT: a short text that says who the customer is, signed with the chat window's secret, valid for an hour."""
    def pack(value: bytes) -> str:
        return base64.urlsafe_b64encode(value).rstrip(b"=").decode()

    text = ".".join(pack(json.dumps(part).encode()) for part in [
        {"alg": "HS256", "typ": "JWT"}, {"user_id": user_id, "exp": int(time.time()) + 3600}])
    return text + "." + pack(hmac.new(secret.encode(), text.encode(), hashlib.sha256).digest())


def chat_page(app_id: str, token: str):
    """A page only this computer can open, on a port of its own: the tunnel must not hand out a signed customer."""
    boot = json.dumps({"api_base": "https://api-iam.intercom.io", "app_id": app_id, "intercom_user_jwt": token})
    page = f"""<!doctype html><title>Intercom trial</title><h1>Intercom trial</h1>
<p>Write any message in the chat window at the bottom right. Use no real data. Then go back to the terminal.</p>
<script>
window.Intercom = function () {{ window.Intercom.q.push(arguments) }}; window.Intercom.q = [];
window.Intercom("boot", {boot}); window.Intercom("show");
</script><script async src="https://widget.intercom.io/widget/{app_id}"></script>"""

    class Handler(QuietHandler):
        def do_GET(self):
            self.answer(200, page.encode())

    server, port = serve(Handler)
    return f"http://127.0.0.1:{port}/", lambda: (server.shutdown(), server.server_close())


# --- Calling Intercom -------------------------------------------------------------------------------------------------

class Answer(NamedTuple):
    status: int
    body: dict

    def __str__(self):
        codes = [str(error.get("code")) for error in self.body.get("errors") or []]
        return " ".join([str(self.status), *codes])


class Intercom:
    def __init__(self, api: str):
        self.api = api

    def call(self, key: str, method: str, path: str, body: dict | None = None) -> Answer:
        request = urllib.request.Request(self.api + path, json.dumps(body).encode() if body else None, {
            "Authorization": f"Bearer {key}", "Intercom-Version": API_VERSION, "Content-Type": "application/json",
            "Accept": "application/json", "User-Agent": "opsagent-trial"}, method=method)
        try:
            with urllib.request.urlopen(request, timeout=10) as answer:
                return Answer(answer.status, json.loads(answer.read() or b"{}"))
        except urllib.error.HTTPError as error:
            try:
                return Answer(error.code, json.loads(error.read()))
            except ValueError:
                return Answer(error.code, {})
        except OSError:
            return Answer(0, {"errors": [{"code": "not_reachable"}]})


def parts_of(conversation: dict) -> list[dict]:
    return (conversation.get("conversation_parts") or {}).get("conversation_parts") or []


def wait_for(seconds: float, look):
    """Looks again and again until there is something, or the time is up."""
    end = time.monotonic() + seconds
    while not (found := look()) and time.monotonic() < end:
        time.sleep(min(1, seconds / 20))
    return found


# --- The trial --------------------------------------------------------------------------------------------------------

class Trial:
    def __init__(self, settings, api, folder, tunnel, ask, open_page, wait, settle):
        self.settings, self.tunnel, self.ask, self.open_page = settings, tunnel, ask, open_page
        self.wait, self.settle = wait, settle
        self.intercom, self.out = Intercom(api), Output(settings, folder)
        self.read_key, self.reply_key = settings["INTERCOM_READ_TOKEN"], settings["INTERCOM_REPLY_TOKEN"]
        self.run_number = datetime.now().strftime("%Y%m%d%H%M%S")
        self.abilities: dict[str, dict] = {}
        self.answers: dict[str, object] = {}
        self.admin = self.conversation = ""
        self.contact = None
        self.ours: set[str] = set()
        self.bot = None

    def record(self, name: str, worked: bool | None, came_back):
        result = {True: "worked", False: "did not work", None: "not tried"}[worked]
        self.abilities[name] = {"result": result, "came back": str(came_back)}
        self.out.say(f"  {name}: {result} ({came_back})")

    def note(self, question: str, answer):
        self.answers[question] = answer
        self.out.say(f"  {question}: {answer}")

    def everything(self) -> dict:
        listener = Listener(self.settings["INTERCOM_CLIENT_SECRET"], PORT) if self.tunnel else None
        stop_tunnel = None
        try:
            self.who_are_we()
            if listener:
                address, stop_tunnel = self.tunnel(listener.port)
                self.is_reachable(address)
                self.set_address(listener, address)
                self.chat_window(listener)
            self.make_conversation()
            if listener:
                self.signed_notice(listener)
            if self.conversation:
                self.read()
                self.reply_with_the_read_key()
                self.write("reply", "reply", {"message_type": "comment", "body": "This is a test reply from OpsAgent."})
                self.write("internal note", "reply", {"message_type": "note", "body": "This is a test note."})
                self.assign()
                self.reply_as_a_bot()
                self.staff_answer()
            if listener and self.conversation and self.contact:
                self.repeated_notice(listener)
        finally:
            if stop_tunnel:
                stop_tunnel()
            if listener:
                listener.stop()
            results = {"date": datetime.now().date().isoformat(), "API version": API_VERSION,
                       "abilities": self.abilities, "answers": self.answers}
            self.out.save("results", results, replaced=True)
        return results

    def who_are_we(self):
        answer = self.intercom.call(self.reply_key, "GET", "/me")
        if answer.status != 200:
            raise SystemExit(f"INTERCOM_REPLY_TOKEN: Intercom answered {answer} when asked whose key it is.")
        self.admin = str(answer.body["id"])
        if (answer.body.get("app") or {}).get("id_code") != self.settings["INTERCOM_APP_ID"]:
            raise SystemExit("INTERCOM_REPLY_TOKEN and INTERCOM_APP_ID are of two workspaces. Nothing was done.")
        self.out.say(f"Replies are sent as teammate {self.admin} (INTERCOM_REPLY_ADMIN_ID in .env).")

    def is_reachable(self, address: str):
        """Calls ourselves from outside first: a tunnel can say it is ready while its address does not exist yet."""
        self.out.say("Checking the tunnel from outside. This can take two minutes.")

        request = urllib.request.Request(address + PATH, method="HEAD")

        def look():
            time.sleep(min(5, self.wait / 50))  # Asked too early, "no such name" is remembered for a minute.
            try:
                with urllib.request.urlopen(request, timeout=10) as answer:
                    return answer.status == 200
            except OSError:
                return False

        if not wait_for(self.wait, look):
            raise SystemExit("The tunnel is up, but its address cannot be reached from outside. Nothing was changed in "
                             "Intercom. Try again later, or use another tunnel (--address, see README.md).")

    def set_address(self, listener: Listener, address: str):
        self.out.say("\nIn the app 'OpsAgent reading', page Webhooks, paste this address and save:")
        self.out.say(f"\n  {address}{PATH}\n")
        before = listener.checks
        for _ in range(3):
            self.ask("Press Enter when it is saved. ")
            if listener.checks > before:
                return self.out.say("  Intercom has checked the address.")
            self.out.say("  Intercom has not checked the address yet. Is it saved, without an error?")

    def chat_window(self, listener: Listener):
        """A signed-in customer writes. Who does Intercom say it is, and what does it post by itself?"""
        user_id = f"trial-signed-in-{self.run_number}"
        address, stop = chat_page(self.settings["INTERCOM_APP_ID"],
                                  signed_customer(user_id, self.settings["INTERCOM_MESSENGER_SECRET"]))
        try:
            self.out.say(f"\nWrite one message in the chat window that opens now: {address}")
            self.open_page(address)
            found = wait_for(self.wait, lambda: self.find_conversation_of(user_id, listener))
            if not found:
                return self.note("the signed-in customer's number comes back as external_id",
                                 "no conversation with that number was found")
            self.note("the signed-in customer's number comes back as external_id", "yes")
            self.out.say(f"  Waiting {self.settle:.0f} seconds for messages that Intercom posts by itself.")
            time.sleep(self.settle)
        finally:
            stop()
        conversation = self.intercom.call(self.read_key, "GET", f"/conversations/{found}").body
        self.out.save("conversation-from-chat-window", conversation)
        self.conversation = found
        self.automatic_messages(conversation)

    def find_conversation_of(self, user_id: str, listener: Listener) -> str | None:
        """In the notices first, then in Intercom itself: this must also work when no notice arrives."""
        items = [notice.get("data", {}).get("item") or {} for notice in listener.notices]
        if not any(self.is_from(item, user_id) for item in items):
            newest = self.intercom.call(self.read_key, "GET", "/conversations?per_page=20")
            items = newest.body.get("conversations") or []
        return next((str(item["id"]) for item in items if self.is_from(item, user_id)), None)

    @staticmethod
    def is_from(conversation: dict, user_id: str) -> bool:
        contacts = (conversation.get("contacts") or {}).get("contacts") or []
        return any(contact.get("external_id") == user_id for contact in contacts)

    def automatic_messages(self, conversation: dict):
        source = conversation.get("source") or {}
        kinds: dict[str, dict] = {}
        for part in [{**source, "part_type": f"source, {source.get('delivered_as')}"}, *parts_of(conversation)]:
            author = part.get("author") or {}
            if author.get("type") in CUSTOMER:
                continue
            if author.get("type") == "bot":
                self.bot = str(author.get("id"))
            kind = {"part_type": part.get("part_type"), "author.type": author.get("type"),
                    "from_ai_agent": author.get("from_ai_agent"),
                    "app_package_code": "set" if part.get("app_package_code") else None}
            kinds.setdefault(json.dumps(kind), {**kind, "times": 0})["times"] += 1
        self.note("automatic messages", list(kinds.values()))

    def make_conversation(self):
        contact = self.intercom.call(self.reply_key, "POST", "/contacts", {
            "role": "user", "external_id": f"trial-customer-{self.run_number}", "name": "Trial Customer"})
        self.out.save("contact-created", contact.body)
        self.note("create a customer through the API", str(contact))
        if contact.status != 200:
            return
        self.contact = contact.body["id"]
        made = self.intercom.call(self.reply_key, "POST", "/conversations", {
            "from": {"type": "user", "id": self.contact}, "body": "Hello, this is an invented question."})
        self.out.save("conversation-created", made.body)
        self.note("create a conversation through the API", str(made))
        if made.status == 200:
            self.conversation = str(made.body["conversation_id"])
        else:
            self.contact = None

    def signed_notice(self, listener: Listener):
        wait_for(self.wait, lambda: any(about(n)[1] == self.conversation for n in listener.notices) or listener.forged)
        for notice in listener.notices:
            self.out.save("notice-" + str(notice.get("topic")).replace(".", "-"), notice)
        topics = sorted({str(notice.get("topic")) for notice in listener.notices})
        if topics:
            self.record("signed notice", True, "signature right, " + ", ".join(topics))
        elif listener.forged:
            self.record("signed notice", False, "a notice came, but its signature does not fit INTERCOM_CLIENT_SECRET; "
                                                "is it the client secret of 'OpsAgent reading'?")
        else:
            self.record("signed notice", False, "none arrived")

    def read(self):
        answer = self.intercom.call(self.read_key, "GET", f"/conversations/{self.conversation}")
        self.out.save("conversation-read", answer.body)
        self.record("read", answer.status == 200, answer)
        gone = self.intercom.call(self.read_key, "GET", "/conversations/1")
        self.out.save("conversation-gone", gone.body)
        self.note("reading a conversation that does not exist", str(gone))

    def reply_with_the_read_key(self):
        """The reading app must be refused here: that is what makes its key safe to hand to more code (D-074)."""
        answer = self.intercom.call(self.read_key, "POST", f"/conversations/{self.conversation}/reply", {
            "type": "admin", "admin_id": self.admin, "message_type": "note", "body": "This must be refused."})
        self.out.save("reply-with-read-key", answer.body)
        self.record("read-only key", answer.status in (401, 403), f"replying with it: {answer}")

    def write(self, name: str, path: str, body: dict) -> Answer:
        body = {"type": "admin", "admin_id": self.admin, **body}
        answer = self.intercom.call(self.reply_key, "POST", f"/conversations/{self.conversation}/{path}", body)
        self.out.save(name.replace(" ", "-"), answer.body)
        self.record(name, answer.status == 200, answer)
        mine = [part for part in parts_of(answer.body) if str((part.get("author") or {}).get("id")) == self.admin
                and str(part.get("id")) not in self.ours]
        self.ours.update(str(part["id"]) for part in mine)
        if name == "reply" and mine:
            marked = "yes" if mine[-1].get("app_package_code") else "no"
            self.note("our reply is marked as made through the API", marked)
        return answer

    def assign(self):
        path = f"/conversations/{self.conversation}/parts"
        body = {"message_type": "assignment", "type": "admin", "admin_id": self.admin}
        # A reply may already have assigned it to its author, and assigning twice is an error.
        self.intercom.call(self.reply_key, "POST", path, {**body, "assignee_id": "0"})
        answer = self.write("assign", "parts", {**body, "assignee_id": self.admin})
        if answer.status == 200 and str(answer.body.get("admin_assignee_id")) != self.admin:
            self.record("assign", False, "200, but the conversation has another assignee")

    def reply_as_a_bot(self):
        """The docs name no way to get a bot of our own, so this only tries the workspace's own bot, with a note."""
        if not self.bot:
            return self.note("write as the workspace's own bot", "not tried, no bot has written")
        answer = self.intercom.call(self.reply_key, "POST", f"/conversations/{self.conversation}/reply", {
            "type": "bot", "bot_id": self.bot, "message_type": "note", "body": "This is a test note, as a bot."})
        self.out.save("note-as-bot", answer.body)
        self.note("write as the workspace's own bot", str(answer))

    def staff_answer(self):
        """The reply key belongs to a person. Does what this person types look different from what OpsAgent sends?"""
        question = "a person's own answer is marked as made through the API"
        if not self.tunnel:
            return self.note(question, "not tried")
        self.ask("\nIn Intercom's inbox, open the conversation of 'Trial Customer' and answer it by hand (any text).\n"
                 "Then press Enter (without an answer, this one question stays open). ")
        answer = self.intercom.call(self.read_key, "GET", f"/conversations/{self.conversation}")
        self.out.save("conversation-after-staff-answer", answer.body)
        typed = [part for part in parts_of(answer.body) if str((part.get("author") or {}).get("id")) == self.admin
                 and part.get("body") and str(part.get("id")) not in self.ours]
        self.note(question, ("yes" if typed[-1].get("app_package_code") else "no") if typed else "not tried")

    def repeated_notice(self, listener: Listener):
        """Refuses the next notice once. Intercom should send it again after about a minute."""
        question = "a repeated notice keeps its number"
        listener.refuse_next = True
        answer = self.intercom.call(self.reply_key, "POST", f"/conversations/{self.conversation}/reply", {
            "type": "user", "message_type": "comment", "intercom_user_id": self.contact, "body": "One more question."})
        if answer.status != 200:
            return self.note(question, f"not tried, the customer's second message failed: {answer}")
        self.out.say("  Refused a notice on purpose; waiting for Intercom to send it again.")
        first = wait_for(self.wait, lambda: listener.refused)
        again = first and wait_for(self.wait, lambda: [n for n in listener.notices if about(n) == about(first)
                                                       and n.get("topic") == "conversation.user.replied"])
        if not again:
            return self.note(question, "it was not sent again" if first else "no notice arrived")
        self.out.save("notice-refused", first)
        self.out.save("notice-sent-again", again[0])
        self.note(question, "yes" if again[0].get("id") == first.get("id") else "no")
        self.note("delivery_attempts, first and again", [n.get("delivery_attempts") for n in (first, again[0])])


def run(settings, *, api=API, folder, tunnel=docker_tunnel, ask=input, open_page=webbrowser.open, wait=240, settle=45):
    return Trial(settings, api, folder, tunnel, ask, open_page, wait, settle).everything()


def main():
    parser = argparse.ArgumentParser(description="Tries Intercom for real and writes down what came back.")
    parser.add_argument("--only-calls", action="store_true",
                        help="no tunnel, no notices, no chat window: only the calls we make; asks nothing")
    parser.add_argument("--address", metavar="https://...",
                        help=f"the public address of a tunnel you started yourself for port {PORT}")
    options = parser.parse_args()
    here = Path(__file__).resolve().parent
    folder = here / "last-run" / datetime.now().strftime("%Y%m%d-%H%M%S")
    tunnel = (lambda port: (options.address.rstrip("/"), lambda: None)) if options.address else docker_tunnel
    results = run(load_settings(here), folder=folder, tunnel=None if options.only_calls else tunnel)
    print(f"\nSaved, with everything personal replaced: {folder}")
    sys.exit(any(ability["result"] == "did not work" for ability in results["abilities"].values()))


if __name__ == "__main__":
    main()
