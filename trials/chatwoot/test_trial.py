"""Tests for the Chatwoot trial that need no Chatwoot. What Chatwoot really does is in docs/integrations/chatwoot.md."""
import hashlib
import hmac
import json
import re
from pathlib import Path

import pytest
import trial

ROOT = Path(__file__).resolve().parents[2]
SECRET = "bot-SECRET-1"
ABILITIES = ["signed notice", "read", "reply", "private note", "assign", "read-only key", "chat window in a browser"]
QUESTIONS = ["Which notices are repeated", "What stays the same in a repeat", "Which automatic messages",
             "How does it name the signed-in customer", "How much memory"]


def sign(raw: bytes, time: str, secret: str = SECRET) -> str:
    return "sha256=" + hmac.new(secret.encode(), time.encode() + b"." + raw, hashlib.sha256).hexdigest()


@pytest.mark.parametrize(("raw", "time", "signature", "good"), [
    (b"{}", "100", sign(b"{}", "100"), True),
    (b"{ }", "100", sign(b"{}", "100"), False),
    (b"{}", "101", sign(b"{}", "100"), False),
    (b"{}", "100", sign(b"{}", "100", "other"), False),
    (b"{}", "100", "", False),
    (b"{}", "100", None, False),
    (b"{}", None, sign(b"{}", "100"), False),
    (b"{}", "100", "sha256=\u00e9", False),
])
def test_signature(raw, time, signature, good):
    assert trial.signature_is_good(raw, time, signature, SECRET) is good


def test_replacing_keeps_the_shape_and_the_relations_but_no_content():
    original = {
        "event": "message_created", "id": 41, "content": "Hello, I am Ana", "message_type": "incoming", "private": False,
        "content_type": "text", "created_at": "2026-12-27T10:00:00.000Z", "source_id": None,
        "sender": {"id": 7, "name": "Ana", "identifier": "ana-1", "email": "ana@private.example", "type": "contact",
                   "phone_number": "+911234567890", "thumbnail": "https://private.example/a.png"},
        "conversation": {"id": 9, "contact_inbox": {"contact_id": 7, "pubsub_token": "tok-SECRET"},
                         "channel": "Channel::WebWidget", "additional_attributes": {
                             "browser": {"browser_name": "Ana's browser"}, "initiated_at": {"timestamp": "her words"}},
                         "custom_attributes": {"Ana's plan": "gold"}, "status": "pending", "uuid": "0a1b-22"},
        "status": "call me on 555 1234"}
    changed = trial.Replacer()(original)
    text = json.dumps(changed)
    for content in ["Ana", "ana", "private.example", "91123", "SECRET", "gold", "0a1b", "her words", "555", "41"]:
        assert content not in text, content
    assert (changed["event"], changed["message_type"], changed["content_type"]) == ("message_created", "incoming", "text")
    assert (changed["private"], changed["source_id"]) == (False, None)
    assert changed["created_at"] == "2026-12-27T10:00:00.000Z"
    assert changed["conversation"]["channel"] == "Channel::WebWidget"
    assert changed["conversation"]["status"] == "pending"
    assert changed["sender"]["id"] == changed["conversation"]["contact_inbox"]["contact_id"]
    assert isinstance(changed["sender"]["id"], int)
    assert trial.leftovers(changed) == []
    assert trial.leftovers(original) != []


def test_no_key_is_printed_or_saved(tmp_path, capsys):
    out = trial.Output([SECRET], tmp_path)
    out.say(f"the key is {SECRET}!")
    assert capsys.readouterr().out == "the key is [key]!\n"
    with pytest.raises(RuntimeError) as error:
        out.save("x", {"type": SECRET}, replaced=True)
    assert SECRET not in str(error.value)
    assert not list(tmp_path.iterdir())


def test_the_record_has_a_dated_result_for_every_ability():
    record = (ROOT / "docs" / "integrations" / "chatwoot.md").read_text(encoding="utf-8")
    for name in ABILITIES:
        assert re.search(rf"(?mi)^\| {name} \| \**(worked|did not work)\** \| \d{{4}}-\d\d-\d\d \| \S", record), name
    for question in QUESTIONS:
        assert question in record


def test_the_saved_examples_are_replaced_ones():
    examples = {path.stem: json.loads(path.read_text(encoding="utf-8"))
                for path in (ROOT / "trials" / "chatwoot" / "examples").glob("*.json")}
    assert {"notice-customer-message", "notice-own-reply", "notice-automatic-message", "conversation-messages",
            "reply", "private-note", "assignment", "refused"} <= examples.keys()
    for name, example in examples.items():
        assert trial.leftovers(example) == [], name
