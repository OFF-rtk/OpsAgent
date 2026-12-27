import os
import subprocess
import sys
import uuid
from collections.abc import Iterator
from pathlib import Path

import psycopg
import pytest
from fastapi.testclient import TestClient

from opsagent.api import create_app

# The database of compose.yaml. Not a setting on purpose: the tests can never be pointed at another server.
SERVER = "postgresql://opsagent:local-only@127.0.0.1:5432"


@pytest.fixture
def database_url() -> Iterator[str]:
    """An empty database for one test, thrown away afterwards."""
    name = f"test_{uuid.uuid4().hex}"
    try:
        server = psycopg.connect(f"{SERVER}/postgres", autocommit=True, connect_timeout=3)
    except psycopg.OperationalError as error:
        pytest.fail(f"The tests need the database. Start it with: docker compose up -d --wait database\n{error}")
    with server:
        server.execute(f'CREATE DATABASE "{name}"'.encode())
        yield f"{SERVER}/{name}"
        server.execute(f'DROP DATABASE "{name}" WITH (FORCE)'.encode())


BACKEND = Path(__file__).resolve().parent.parent
SECRET = "test-signing-secret"


@pytest.fixture
def migrated_url(database_url: str) -> str:
    """A test database with the tables, made by the real command."""
    done = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=BACKEND,
        env=os.environ | {"DATABASE_URL": database_url},
        capture_output=True,
        text=True,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    return database_url


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch, migrated_url: str) -> TestClient:
    monkeypatch.setenv("DATABASE_URL", migrated_url)
    monkeypatch.setenv("CHATWOOT_BOT_SECRET", SECRET)
    return TestClient(create_app())
