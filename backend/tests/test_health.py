"""The health page says whether the API can work, which means: whether it reaches the database (FR-012)."""

import socket

import psycopg
import pytest
from fastapi.testclient import TestClient

from opsagent.api import create_app


def api(monkeypatch: pytest.MonkeyPatch, database_url: str) -> TestClient:
    monkeypatch.setenv("DATABASE_URL", database_url)
    monkeypatch.setenv("CHATWOOT_BOT_SECRET", "test-signing-secret")
    return TestClient(create_app())


def test_ok_with_the_database(monkeypatch: pytest.MonkeyPatch, database_url: str):
    response = api(monkeypatch, database_url).get("/health")
    assert (response.status_code, response.json()) == (200, {"status": "ok"})


def test_not_ready_without_the_database(monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture):
    with socket.socket() as taken:  # a port that is reserved but never answers, so nothing else can be behind it
        taken.bind(("127.0.0.1", 0))
        address = f"postgresql://user:s3cret@127.0.0.1:{taken.getsockname()[1]}/opsagent"
        response = api(monkeypatch, address).get("/health")
    assert (response.status_code, response.json()) == (503, {"status": "not ready"})
    assert "database" in caplog.text, "the log says why"
    assert "s3cret" not in caplog.text


def test_ok_again_after_the_connection_was_cut(monkeypatch: pytest.MonkeyPatch, database_url: str):
    client = api(monkeypatch, database_url)
    assert client.get("/health").status_code == 200
    with psycopg.connect(database_url, autocommit=True) as other:
        other.execute(
            "SELECT pg_terminate_backend(pid) FROM pg_stat_activity"
            " WHERE datname = current_database() AND pid <> pg_backend_pid()"
        )
    assert client.get("/health").status_code == 200
