"""The story command: what happened to one conversation, in order (FR-009, SC-004)."""

import os
import re
import subprocess
import sys

from fastapi.testclient import TestClient
from notices import customer_message, send


def story(database_url: str, *arguments: str) -> tuple[int, str]:
    done = subprocess.run(
        [sys.executable, "-m", "opsagent.story", *arguments],
        env=os.environ | {"DATABASE_URL": database_url},
        capture_output=True,
        text=True,
        timeout=30,
    )
    return done.returncode, done.stdout + done.stderr


def test_the_steps_of_one_conversation_in_order(client: TestClient, migrated_url: str):
    for message, conversation in [(101, 7), (101, 7), (900, 8), (102, 7)]:
        assert send(client, customer_message(message, conversation)) == 200
    code, output = story(migrated_url, "7")
    assert code == 0, output
    when = r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d UTC"
    lines = output.splitlines()
    assert lines[0] == "Conversation 7"
    assert [re.sub(when, "when", line).split() for line in lines[1:]] == [
        ["when", "notice", "saved", "message", "101"],
        ["when", "notice", "repeated", "message", "101"],
        ["when", "notice", "saved", "message", "102"],
    ]


def test_it_says_when_it_knows_nothing(migrated_url: str):
    assert story(migrated_url, "999") == (0, "Nothing is known about conversation 999.\n")


def test_it_needs_one_conversation_number(migrated_url: str):
    for arguments in [(), ("seven",), ("7", "8")]:
        code, output = story(migrated_url, *arguments)
        assert code == 2 and "python -m opsagent.story <conversation>" in output, output


def test_without_the_database_it_says_so_and_shows_no_password():
    code, output = story("postgresql://user:s3cret@127.0.0.1:1/opsagent", "7")
    assert code == 1
    assert "database" in output and "Traceback" not in output and "s3cret" not in output
