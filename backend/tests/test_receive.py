"""The address Chatwoot calls (FR-001, 002, 003, 010; SC-003)."""

import json
import logging
import threading
import time
from typing import Any

import psycopg
import pytest
from fastapi.testclient import TestClient
from notices import ADDRESS, customer_message, example, headers, send

NOTHING = {"notices": 0, "jobs": 0, "steps": 0}


def rows(database_url: str, query: str) -> list[tuple[Any, ...]]:
    with psycopg.connect(database_url) as connection:
        return connection.execute(query.encode()).fetchall()


def counts(database_url: str) -> dict[str, int]:
    return {table: rows(database_url, f"SELECT count(*) FROM {table}")[0][0] for table in NOTHING}


def test_a_customers_message_is_saved_with_one_job_and_confirmed(client: TestClient, migrated_url: str):
    assert send(client, customer_message()) == 200
    assert rows(migrated_url, "SELECT message_number, topic, conversation_number, customer_number FROM notices") == [
        (101, "message_created", 7, "id-9000013")
    ]
    assert rows(
        migrated_url,
        "SELECT message_number, jobs.conversation_number, state, tries FROM jobs"
        " JOIN notices ON notices.id = notice_id",
    ) == [(101, 7, "waiting", 0)]
    assert rows(migrated_url, "SELECT conversation_number, kind, details FROM steps") == [
        (7, "notice saved", {"message": 101})
    ]


@pytest.mark.parametrize("table", ["notices", "jobs", "steps"])
def test_it_is_not_confirmed_when_the_save_fails_at_the_very_end(client: TestClient, migrated_url: str, table: str):
    with psycopg.connect(migrated_url) as connection:
        connection.execute(
            b"CREATE FUNCTION fail() RETURNS trigger LANGUAGE plpgsql AS 'BEGIN RAISE ''no room''; END'"
        )
        connection.execute(
            f"CREATE CONSTRAINT TRIGGER at_commit AFTER INSERT ON {table} DEFERRABLE INITIALLY DEFERRED"
            " FOR EACH ROW EXECUTE FUNCTION fail()".encode()
        )
    assert send(client, customer_message()) == 500
    assert counts(migrated_url) == NOTHING


RAW = customer_message()
GOOD = headers(RAW)


@pytest.mark.parametrize(
    ("raw", "sent"),
    [
        (RAW, {}),
        (RAW, {"X-Chatwoot-Timestamp": GOOD["X-Chatwoot-Timestamp"]}),
        (RAW, {"X-Chatwoot-Signature": GOOD["X-Chatwoot-Signature"]}),
        (RAW, headers(RAW, secret="another-secret")),
        (RAW, GOOD | {"X-Chatwoot-Signature": "sha256=" + "0" * 64}),
        (RAW + b" ", GOOD),
        (customer_message(message=102), GOOD),
        (b"not even a notice", {}),
    ],
    ids=["unsigned", "no signature", "no time", "wrong secret", "wrong signature", "a byte added", "changed", "junk"],
)
def test_a_notice_that_is_not_signed_right_is_refused(
    client: TestClient, migrated_url: str, raw: bytes, sent: dict[str, str]
):
    assert client.post(ADDRESS, content=raw, headers=sent).status_code == 401
    assert counts(migrated_url) == NOTHING


def test_a_rightly_signed_notice_older_than_5_minutes_is_refused(client: TestClient, migrated_url: str):
    old = headers(RAW, at=time.time() - 301)
    assert client.post(ADDRESS, content=RAW, headers=old).status_code == 401
    assert counts(migrated_url) == NOTHING
    recent = headers(RAW, at=time.time() - 290)
    assert client.post(ADDRESS, content=RAW, headers=recent).status_code == 200


def test_the_same_notice_twice_is_one_notice_and_one_job(client: TestClient, migrated_url: str):
    assert [send(client, customer_message()) for _ in range(2)] == [200, 200]
    assert counts(migrated_url) == {"notices": 1, "jobs": 1, "steps": 2}
    assert rows(migrated_url, "SELECT kind, details FROM steps ORDER BY id") == [
        ("notice saved", {"message": 101}),
        ("notice repeated", {"message": 101}),
    ]


def test_the_same_notice_twice_at_the_same_moment(client: TestClient, migrated_url: str):
    answers: list[int] = []
    senders = [threading.Thread(target=lambda: answers.append(send(client, customer_message()))) for _ in range(2)]
    with psycopg.connect(migrated_url) as blocker:  # both reach the table and wait, then go on together
        blocker.execute(b"LOCK TABLE notices IN EXCLUSIVE MODE")
        for sender in senders:
            sender.start()
        time.sleep(0.7)
        assert answers == [], "nothing is confirmed before it is saved"
    for sender in senders:
        sender.join(10)
    assert answers == [200, 200]
    assert counts(migrated_url) == {"notices": 1, "jobs": 1, "steps": 2}


def private_note() -> bytes:
    return customer_message(private=True, message_type="outgoing")


@pytest.mark.parametrize(
    "raw",
    [
        json.dumps(example("notice-automatic-message")).encode(),
        json.dumps(example("notice-own-reply")).encode(),
        private_note(),
        customer_message(private=True),
        customer_message(event="message_updated"),
        json.dumps({"event": "conversation_status_changed", "id": 7}).encode(),
    ],
    ids=["automatic", "own reply", "private note", "private", "updated", "status"],
)
def test_a_notice_about_something_else_is_confirmed_and_not_saved(client: TestClient, migrated_url: str, raw: bytes):
    assert send(client, raw) == 200
    assert counts(migrated_url) == NOTHING


@pytest.mark.parametrize(
    "raw",
    [
        b"not json",
        b"\xff\xfe",
        b"[1, 2]",
        b"[" * 100_000,
        customer_message(id=None),
        customer_message(id="101"),
        customer_message(id=True),
        customer_message(id=2**70),
        json.dumps(example("notice-customer-message") | {"conversation": None}).encode(),
    ],
    ids=["text", "bytes", "a list", "too deep", "no number", "text number", "yes", "too large", "no conversation"],
)
def test_a_notice_we_cannot_read_is_confirmed_logged_and_not_saved(
    client: TestClient, migrated_url: str, raw: bytes, caplog: pytest.LogCaptureFixture
):
    assert send(client, raw) == 200
    assert counts(migrated_url) == NOTHING
    assert "could not be read" in caplog.text


MARKER = "zebra-marker-4711"


def marked(value: Any) -> Any:
    """Every text a customer can choose, in every place Chatwoot repeats it."""
    if isinstance(value, dict):
        chosen = {"content", "processed_message_content", "name", "email"}
        items: dict[str, Any] = value  # pyright: ignore[reportUnknownVariableType]
        return {key: MARKER if key in chosen else marked(item) for key, item in items.items()}
    if isinstance(value, list):
        return [marked(item) for item in value]  # pyright: ignore[reportUnknownVariableType]
    return value


def test_the_customers_text_is_in_no_table_and_no_log_line(
    client: TestClient, migrated_url: str, caplog: pytest.LogCaptureFixture
):
    caplog.set_level(logging.DEBUG)
    raw = json.dumps(marked(example("notice-customer-message"))).encode()
    assert raw.count(MARKER.encode()) > 3
    assert send(client, raw) == 200
    assert send(client, raw) == 200
    assert client.post(ADDRESS, content=raw, headers={}).status_code == 401
    assert send(client, raw[:-1]) == 200  # unreadable
    tables = rows(migrated_url, "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
    stored = str([rows(migrated_url, f"SELECT row_to_json(t) FROM {name} t") for (name,) in tables])
    assert "message_created" in stored and MARKER not in stored
    with psycopg.connect(migrated_url) as connection:
        connection.execute(b"DROP TABLE steps")  # so that saving fails, and the failure is logged
    assert send(client, json.dumps(marked(example("notice-customer-message")) | {"id": 5}).encode()) == 500
    assert caplog.text and MARKER not in caplog.text
