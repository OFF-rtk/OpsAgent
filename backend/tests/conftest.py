import uuid
from collections.abc import Iterator

import psycopg
import pytest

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
