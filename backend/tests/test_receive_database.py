"""A database that is off, silent or slow: we answer before Chatwoot gives up, after 5 seconds (issue 21, D-100)."""

import socket
import threading
import time
from collections.abc import Callable, Iterator

import psycopg
import pytest
from conftest import SECRET
from fastapi.testclient import TestClient
from notices import customer_message, send
from slow_database import SlowDatabase

from opsagent.api import create_app

CHATWOOT_GIVES_UP = 5.0


@pytest.fixture
def database(migrated_url: str) -> Iterator[SlowDatabase]:
    database = SlowDatabase(migrated_url)
    yield database
    database.close()


@pytest.fixture
def api(monkeypatch: pytest.MonkeyPatch, database: SlowDatabase) -> TestClient:
    monkeypatch.setenv("DATABASE_URL", database.url)
    monkeypatch.setenv("CHATWOOT_BOT_SECRET", SECRET)
    return TestClient(create_app())


def in_time[T](database: SlowDatabase, *calls: Callable[[], T]) -> list[T]:
    """Runs the calls at once; each must answer while Chatwoot still waits."""
    answers: list[T] = []

    def answer(call: Callable[[], T]) -> None:
        answers.append(call())

    threads = [threading.Thread(target=answer, args=(call,), daemon=True) for call in calls]
    end = time.monotonic() + CHATWOOT_GIVES_UP
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(max(0.0, end - time.monotonic()))
    if any(thread.is_alive() for thread in threads):
        database.close()  # lets the waiting calls end, so that the test run does
        for thread in threads:
            thread.join(10)
        pytest.fail(f"no answer within {CHATWOOT_GIVES_UP} seconds")
    return answers


def saved(migrated_url: str) -> int:
    with psycopg.connect(migrated_url) as connection:
        return connection.execute("SELECT count(*) FROM jobs").fetchall()[0][0]


def health(api: TestClient) -> int:
    return api.get("/health").status_code


def test_a_database_that_is_off(monkeypatch: pytest.MonkeyPatch):
    with socket.socket() as taken:  # a port that is reserved and refuses
        taken.bind(("127.0.0.1", 0))
        monkeypatch.setenv("DATABASE_URL", f"postgresql://user:s3cret@127.0.0.1:{taken.getsockname()[1]}/opsagent")
        monkeypatch.setenv("CHATWOOT_BOT_SECRET", SECRET)
        assert send(TestClient(create_app()), customer_message()) == 500


def test_silent_from_the_start(api: TestClient, database: SlowDatabase):
    database.freeze()
    assert in_time(database, lambda: send(api, customer_message())) == [500]
    assert in_time(database, lambda: health(api)) == [503]


@pytest.mark.parametrize(("call", "expected"), [("notice", 500), ("health", 503)])
def test_silent_after_it_answered_before(api: TestClient, database: SlowDatabase, call: str, expected: int):
    assert health(api) == 200  # a connection is now kept for the next request
    database.freeze()
    assert in_time(database, lambda: send(api, customer_message()) if call == "notice" else health(api)) == [expected]


def test_silent_with_many_requests_at_once(api: TestClient, database: SlowDatabase):
    assert health(api) == 200
    database.freeze()
    calls = [lambda number=number: send(api, customer_message(message=number)) for number in range(1, 25)]
    assert in_time(database, *calls) == [500] * 24


def test_each_answer_slow_but_together_too_slow(api: TestClient, database: SlowDatabase):
    """No single wait is too long here: only the limit on the whole wait ends it."""
    assert health(api) == 200
    database.delay = 1.0
    assert in_time(database, lambda: send(api, customer_message())) == [500]


def test_the_next_try_works_when_it_answers_again(api: TestClient, database: SlowDatabase, migrated_url: str):
    assert health(api) == 200
    database.freeze()
    assert in_time(database, lambda: send(api, customer_message())) == [500]
    database.thaw()
    assert in_time(database, lambda: send(api, customer_message())) == [200]
    assert health(api) == 200
    assert saved(migrated_url) == 1
