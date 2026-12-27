"""The rules the database itself keeps (plan: what is stored)."""

from collections.abc import Iterator

import psycopg
import pytest

NOTICE = b"INSERT INTO notices (message_number, topic, conversation_number) VALUES (%s, 'message_created', 7)"
JOB = (
    b"INSERT INTO jobs (notice_id, conversation_number, state)"
    b" SELECT id, 7, %s FROM notices WHERE message_number = %s"
)


@pytest.fixture
def database(migrated_url: str) -> Iterator[psycopg.Connection]:
    with psycopg.connect(migrated_url, autocommit=True) as connection:
        for message in (1, 2):
            connection.execute(NOTICE, [message])
        yield connection


def test_one_notice_for_each_message(database: psycopg.Connection):
    with pytest.raises(psycopg.errors.UniqueViolation):
        database.execute(NOTICE, [1])


def test_one_job_for_each_notice(database: psycopg.Connection):
    database.execute(JOB, ["waiting", 1])
    with pytest.raises(psycopg.errors.UniqueViolation):
        database.execute(JOB, ["done", 1])


def test_only_the_four_states(database: psycopg.Connection):
    with pytest.raises(psycopg.errors.CheckViolation):
        database.execute(JOB, ["paused", 1])


def test_one_running_job_in_a_conversation(database: psycopg.Connection):
    database.execute(JOB, ["running", 1])
    with pytest.raises(psycopg.errors.UniqueViolation):
        database.execute(JOB, ["running", 2])
    database.execute(JOB, ["waiting", 2])


def test_a_step_is_never_changed_but_can_be_deleted_with_age(database: psycopg.Connection):
    database.execute("INSERT INTO steps (conversation_number, kind) VALUES (7, 'notice saved')")
    with pytest.raises(psycopg.errors.RaiseException):
        database.execute("UPDATE steps SET kind = 'other'")
    database.execute("DELETE FROM steps")
