"""The only code that knows what Chatwoot's notices look like, against recorded ones."""

import json
import time

import pytest
from notices import customer_message, example, headers

from opsagent.adapters.helpdesk.base import Notice, Skipped
from opsagent.adapters.helpdesk.chatwoot_notices import parse, verify

RAW = b'{"event": "message_created"}'
NOW = 1_800_000_000.0


def signed(at: float) -> tuple[str, str]:
    found = headers(RAW, secret="key", at=at)
    return found["X-Chatwoot-Timestamp"], found["X-Chatwoot-Signature"]


def test_the_signature_covers_the_time_and_the_exact_bytes():
    at, signature = signed(NOW)
    assert verify(RAW, at, signature, "key", now=NOW)
    assert not verify(RAW + b" ", at, signature, "key", now=NOW)
    assert not verify(RAW, str(int(NOW) + 1), signature, "key", now=NOW)
    assert not verify(RAW, at, signature, "other", now=NOW)
    assert not verify(RAW, at, signature.removeprefix("sha256="), "key", now=NOW)
    assert not verify(RAW, at, "sha256=é", "key", now=NOW)
    assert not verify(RAW, None, signature, "key", now=NOW)
    assert not verify(RAW, at, None, "key", now=NOW)


@pytest.mark.parametrize(("age", "accepted"), [(0, True), (300, True), (301, False)])
def test_five_minutes_and_no_more(age: int, accepted: bool):
    at, signature = signed(NOW - age)
    assert verify(RAW, at, signature, "key", now=NOW) is accepted


def test_a_rightly_signed_time_that_is_no_number():
    raw_at = "soon"
    signature = headers(RAW, secret="key", at=NOW)["X-Chatwoot-Signature"]
    assert not verify(RAW, raw_at, signature, "key", now=time.time())


def test_a_customers_message():
    raw = json.dumps(example("notice-customer-message")).encode()
    assert parse(raw) == Notice(
        message_number=9000001, topic="message_created", conversation_number=9000001, customer_number="id-9000013"
    )


def test_a_customer_without_a_number_is_still_received():
    found = parse(customer_message(sender=None))
    assert isinstance(found, Notice) and found.customer_number is None


@pytest.mark.parametrize("name", ["notice-automatic-message", "notice-own-reply"])
def test_messages_that_are_not_a_customers(name: str):
    assert parse(json.dumps(example(name)).encode()) is Skipped.NOT_FOR_US


def test_what_cannot_be_read():
    assert parse(b"{") is Skipped.UNREADABLE
