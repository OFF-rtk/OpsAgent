"""Tests for the Intercom trial, against a small fake Intercom. No network and no real key.

They prove that the script does what it says. What Intercom really does is in docs/integrations/intercom.md.
"""
import base64
import hashlib
import hmac
import json
import re
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import trial

ROOT = Path(__file__).resolve().parents[2]
SETTINGS = {
    "INTERCOM_APP_ID": "wrkspc1",
    "INTERCOM_READ_TOKEN": "read-token-SECRET-1",
    "INTERCOM_REPLY_TOKEN": "reply-token-SECRET-2",
    "INTERCOM_CLIENT_SECRET": "client-SECRET-3",
    "INTERCOM_MESSENGER_SECRET": "messenger-SECRET-4",
}
PERSONAL = ["Ritik Example", "ritik@private.example", "203.0.113.42", "Hello, my real text"]
ABILITIES = ["signed notice", "read", "reply", "internal note", "assign", "read-only key"]


def sign(raw: bytes, secret: str = SETTINGS["INTERCOM_CLIENT_SECRET"]) -> str:
    return "sha1=" + hmac.new(secret.encode(), raw, hashlib.sha1).hexdigest()


def post(url: str, raw: bytes, signature: str | None) -> int:
    headers = {"X-Hub-Signature": signature} if signature else {}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, raw, headers), timeout=5) as answer:
            return answer.status
    except urllib.error.HTTPError as error:
        return error.code


class FakeIntercom:
    """Knows two keys, keeps conversations, and sends signed notices; sends once more when one is not confirmed."""

    def __init__(self, read_key_can_reply=False, repeat_keeps_number=True):
        self.read_key_can_reply = read_key_can_reply
        self.repeat_keeps_number = repeat_keeps_number
        self.conversations: dict[str, dict] = {}
        self.notices_to = ""
        self.number = 700
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def answer(self, status, body):
                raw = json.dumps(body).encode()
                self.send_response(status)
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def handle_call(self):
                length = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(length) or b"{}")
                self.answer(*fake.handle(self.command, self.path.split("?")[0], self.headers["Authorization"], body))

            do_GET = do_POST = handle_call

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.server.server_port}"

    def next(self) -> str:
        self.number += 1
        return str(self.number)

    def new_conversation(self, author: dict, external_id: str) -> str:
        number = self.next()
        self.conversations[number] = {
            "type": "conversation", "id": number, "admin_assignee_id": 0,
            "source": {"type": "conversation", "id": self.next(), "delivered_as": "customer_initiated",
                       "body": f"<p>{PERSONAL[3]}</p>", "user_ip": PERSONAL[2], "author": author},
            "contacts": {"type": "contact.list",
                         "contacts": [{"type": "contact", "id": author["id"], "external_id": external_id}]},
            "conversation_parts": {"type": "conversation_part.list", "conversation_parts": []}}
        self.notify("conversation.user.created", number)
        return number

    def add(self, conversation: str, part_type: str, author: dict, by_api=True) -> dict:
        self.conversations[conversation]["conversation_parts"]["conversation_parts"].append(
            {"type": "conversation_part", "id": self.next(), "part_type": part_type, "author": author,
             "body": f"<p>{PERSONAL[3]}</p>", "app_package_code": "opsagent-replying" if by_api else None})
        return self.conversations[conversation]

    def notify(self, topic: str, conversation: str):
        notice = {"type": "notification_event", "topic": topic, "id": "notif_" + self.next(), "app_id": "wrkspc1",
                  "delivery_attempts": 1, "data": {"type": "notification_event_data",
                                                   "item": json.loads(json.dumps(self.conversations[conversation]))}}

        def send():
            raw = json.dumps(notice).encode()
            if self.notices_to and post(self.notices_to, raw, sign(raw)) != 200:
                time.sleep(0.05)
                notice["delivery_attempts"] = 2
                if not self.repeat_keeps_number:
                    notice["id"] = "notif_" + self.next()
                raw = json.dumps(notice).encode()
                post(self.notices_to, raw, sign(raw))

        threading.Thread(target=send, daemon=True).start()

    def handle(self, method, path, authorization, body):
        admin = {"type": "admin", "id": "55", "name": PERSONAL[0], "email": PERSONAL[1]}
        may_write = authorization == f"Bearer {SETTINGS['INTERCOM_REPLY_TOKEN']}" or self.read_key_can_reply
        refused = {"type": "error.list", "request_id": "r1", "errors": [
            {"code": "token_unauthorized", "message": "Not authorized to access resource"}]}
        if method == "POST" and not may_write:
            return 401, refused
        if path == "/me":
            return 200, admin | {"app": {"type": "app", "id_code": "wrkspc1", "region": "US"}}
        if path == "/contacts":
            self.external_id = body["external_id"]
            return 200, {"type": "contact", "id": "c0ffee", "external_id": body["external_id"], "name": body["name"]}
        if path == "/conversations" and method == "POST":
            number = self.new_conversation({"type": "user", "id": body["from"]["id"]}, self.external_id)
            return 200, {"type": "user_message", "id": self.next(), "conversation_id": number}
        if path == "/conversations":
            return 200, {"type": "conversation.list", "conversations": list(self.conversations.values())}
        number, _, action = path.removeprefix("/conversations/").partition("/")
        if not action:
            return 200, self.conversations[number]
        if action == "parts":
            self.conversations[number]["admin_assignee_id"] = int(body["assignee_id"])
            return 200, self.add(number, "assignment", admin)
        if body["type"] == "user":
            conversation = self.add(number, "comment", {"type": "user", "id": body["intercom_user_id"]})
            self.notify("conversation.user.replied", number)
            return 200, conversation
        author = {"type": "bot", "id": body["bot_id"], "name": "Fin"} if body["type"] == "bot" else admin
        return 200, self.add(number, body["message_type"], author)


@pytest.fixture
def run(tmp_path, capsys):
    """Runs the whole trial against a fake and returns (results, everything printed, folder of saved files)."""

    def go(**fake_options):
        fake = FakeIntercom(**fake_options)

        def tunnel(port):
            fake.notices_to = f"http://127.0.0.1:{port}{trial.PATH}"
            return f"http://127.0.0.1:{port}", lambda: None

        def customer_writes(page_url):
            page = urllib.request.urlopen(page_url, timeout=5).read().decode()
            claims = re.search(r"[\w-]+\.([\w-]+)\.[\w-]+", page.split("intercom_user_jwt")[1]).group(1)
            user = json.loads(base64.urlsafe_b64decode(claims + "=="))["user_id"]
            number = fake.new_conversation({"type": "user", "id": "beef01"}, user)
            bot = {"type": "bot", "id": "77", "name": "Fin", "from_ai_agent": False}
            fake.add(number, "comment", bot, by_api=False)

        results = trial.run(SETTINGS, api=fake.url, folder=tmp_path, tunnel=tunnel, ask=lambda text: "",
                            open_page=customer_writes, wait=3, settle=0.2)
        return results, "".join(capsys.readouterr()), tmp_path

    return go


def test_every_ability_is_tried_and_recorded(run):
    results, _, folder = run()
    assert {name: results["abilities"][name]["result"] for name in ABILITIES} == dict.fromkeys(ABILITIES, "worked")
    assert json.loads((folder / "results.json").read_text())["abilities"].keys() == set(ABILITIES)


def test_the_four_extra_questions_are_answered(run):
    results, _, _ = run()
    answers = results["answers"]
    assert answers["a repeated notice keeps its number"] == "yes"
    assert answers["our reply is marked as made through the API"] == "yes"
    assert answers["the signed-in customer's number comes back as external_id"] == "yes"
    assert answers["automatic messages"] == [
        {"part_type": "comment", "author.type": "bot", "from_ai_agent": False, "app_package_code": None, "times": 1}]


def test_a_repeat_with_a_new_number_is_noticed(run):
    results, _, _ = run(repeat_keeps_number=False)
    assert results["answers"]["a repeated notice keeps its number"] == "no"


def test_a_read_key_that_can_reply_is_recorded_as_not_worked(run):
    results, _, _ = run(read_key_can_reply=True)
    assert results["abilities"]["read-only key"]["result"] == "did not work"


def test_an_ability_that_intercom_refuses_is_recorded_and_the_rest_goes_on(run, monkeypatch):
    real = FakeIntercom.handle

    def no_assigning(self, method, path, authorization, body):
        if path.endswith("/parts"):
            return 403, {"type": "error.list", "errors": [{"code": "action_forbidden", "message": "No for 12 a@b.c"}]}
        return real(self, method, path, authorization, body)

    monkeypatch.setattr(FakeIntercom, "handle", no_assigning)
    results, _, _ = run()
    assert results["abilities"]["assign"] == {"result": "did not work", "came back": "403 action_forbidden"}
    assert results["answers"]["the signed-in customer's number comes back as external_id"] == "yes"


def test_an_unreachable_tunnel_stops_before_anyone_is_asked(tmp_path):
    def broken_tunnel(port):
        return "http://127.0.0.1:1", lambda: stopped.append(True)

    def ask(text):
        raise AssertionError("asked although the address does not work")

    stopped = []
    with pytest.raises(SystemExit, match="cannot be reached"):
        trial.run(SETTINGS, api=FakeIntercom().url, folder=tmp_path, tunnel=broken_tunnel, ask=ask, wait=0.5)
    assert stopped == [True]


def test_no_key_and_nothing_personal_is_printed_or_saved(run):
    _, printed, folder = run()
    saved = {path.name: path.read_text(encoding="utf-8") for path in folder.iterdir()}
    assert len(saved) > 5
    for text in [printed, *saved.values()]:
        for value in [v for k, v in SETTINGS.items() if k != "INTERCOM_APP_ID"] + PERSONAL:
            assert value not in text


def test_saying_or_saving_a_key_is_stopped(tmp_path, capsys):
    out = trial.Output(SETTINGS, tmp_path)
    out.say("the key is read-token-SECRET-1!")
    assert "SECRET" not in capsys.readouterr().out
    with pytest.raises(RuntimeError) as error:
        out.save("x", {"type": "client-SECRET-3"}, replaced=True)
    assert "SECRET" not in str(error.value)
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize(("raw", "signature", "good"), [
    (b'{"a":1}', sign(b'{"a":1}'), True),
    (b'{"a":2}', sign(b'{"a":1}'), False),
    (b'{"a":1}', sign(b'{"a":1}', "another secret"), False),
    (b'{"a":1}', "sha1=", False),
    (b'{"a":1}', "", False),
    (b'{"a":1}', None, False),
    (b'{"a":1}', "sha1=\u00e9", False),
])
def test_signature(raw, signature, good):
    assert trial.signature_is_good(raw, signature, SETTINGS["INTERCOM_CLIENT_SECRET"]) is good


def test_the_listener_refuses_forged_notices_and_answers_the_address_check():
    listener = trial.Listener(SETTINGS["INTERCOM_CLIENT_SECRET"])
    url = f"http://127.0.0.1:{listener.port}{trial.PATH}"
    head = urllib.request.Request(url, method="HEAD")
    assert urllib.request.urlopen(head, timeout=5).status == 200
    raw = b'{"type":"notification_event","topic":"t","id":"n1","data":{"item":{"id":"1"}}}'
    assert post(url, raw, None) == 401
    assert post(url, raw, sign(b"other")) == 401
    assert listener.notices == []
    assert listener.forged == 2
    assert post(url, raw, sign(raw)) == 200
    assert [n["id"] for n in listener.notices] == ["n1"]
    listener.stop()


def test_replacing_keeps_the_shape_and_the_relations_but_no_content():
    original = {
        "type": "conversation", "id": "499", "admin_assignee_id": 55, "team_assignee_id": 0, "open": True,
        "title": None, "created_at": 1734537501,
        "source": {"type": "conversation", "delivered_as": "customer_initiated", "body": "<p>Hi, I am Ana</p>",
                   "url": "https://private.example/page?x=1", "user_ip": "203.0.113.42",
                   "author": {"type": "admin", "id": "55", "name": "Ritik", "email": "r@private.example"}},
        "custom_attributes": {"Ritik's plan": "gold"}, "latitude": 12.97,
        "priority": "call me on 555 1234"}
    changed = trial.Replacer()(original)
    text = json.dumps(changed)
    for content in ["499", "Ana", "Ritik", "private.example", "203.0.113", "gold", "12.97", "555"]:
        assert content not in text
    assert changed["type"] == "conversation"
    assert changed["source"]["delivered_as"] == "customer_initiated"
    assert changed["source"]["body"].startswith("<p>")
    assert changed["source"]["author"]["email"].endswith("@example.com")
    assert str(changed["admin_assignee_id"]) == changed["source"]["author"]["id"]
    assert isinstance(changed["admin_assignee_id"], int)
    assert (changed["team_assignee_id"], changed["title"], changed["open"]) == (0, None, True)
    assert changed["created_at"] == 1734537501


def test_missing_settings_are_named_without_values(tmp_path):
    env = tmp_path / ".env"
    env.write_text('INTERCOM_APP_ID="wrkspc1"\nINTERCOM_READ_TOKEN=read-token-SECRET-1\nINTERCOM_REPLY_TOKEN=\n'
                   "# note\n", encoding="utf-8-sig")
    inside = tmp_path / "a" / "b"
    inside.mkdir(parents=True)
    with pytest.raises(SystemExit) as stop:
        trial.load_settings(inside)
    message = str(stop.value)
    for name in ["INTERCOM_REPLY_TOKEN", "INTERCOM_CLIENT_SECRET", "INTERCOM_MESSENGER_SECRET"]:
        assert name in message
    assert "INTERCOM_READ_TOKEN" not in message
    assert "SECRET-1" not in message


def test_settings_are_found_in_a_folder_above(tmp_path):
    (tmp_path / ".env").write_text("".join(f'{k}="{v}"\n' for k, v in SETTINGS.items()))
    inside = tmp_path / "a"
    inside.mkdir()
    assert trial.load_settings(inside) == SETTINGS


def test_the_env_example_has_every_name_and_no_value():
    lines = [line for line in (ROOT / ".env.example").read_text(encoding="utf-8").splitlines()
             if line and not line.startswith("#")]
    assert {line.split("=")[0] for line in lines} == {*SETTINGS, "INTERCOM_REPLY_ADMIN_ID", "DATABASE_URL"}
    assert all(line.endswith("=") for line in lines)


def test_the_record_has_a_dated_result_for_every_ability():
    record = (ROOT / "docs" / "integrations" / "intercom.md").read_text(encoding="utf-8")
    for name in ABILITIES:
        assert re.search(rf"(?mi)^\| {name} \| (worked|did not work) \| \d{{4}}-\d\d-\d\d \|", record), name


def test_the_saved_examples_are_replaced_ones():
    examples = list((ROOT / "trials" / "intercom" / "examples").glob("*.json"))
    assert len(examples) >= 6
    for path in examples:
        assert trial.leftovers(json.loads(path.read_text(encoding="utf-8"))) == [], path.name
