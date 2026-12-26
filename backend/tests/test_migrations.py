"""The database scripts run on an empty database, with the real command (plan: an empty first migration)."""

import os
import subprocess
import sys
from pathlib import Path

import psycopg

BACKEND = Path(__file__).resolve().parent.parent


def alembic(command: str, target: str, database_url: str) -> str:
    done = subprocess.run(
        [sys.executable, "-m", "alembic", command, target],
        cwd=BACKEND,
        env=os.environ | {"DATABASE_URL": database_url},
        capture_output=True,
        text=True,
    )
    return done.stdout + done.stderr if done.returncode else ""


def versions(database_url: str) -> list[tuple[str]]:
    with psycopg.connect(database_url) as connection:
        return connection.execute("SELECT version_num FROM alembic_version").fetchall()


def test_the_scripts_run_forwards_again_and_back(database_url: str):
    assert alembic("upgrade", "head", database_url) == ""
    assert versions(database_url) == [("0001",)]
    assert alembic("upgrade", "head", database_url) == "", "a second run changes nothing"
    assert alembic("downgrade", "base", database_url) == ""
    assert versions(database_url) == []


def test_without_the_address_the_scripts_name_the_setting():
    assert "SettingsError: DATABASE_URL" in alembic("upgrade", "head", "")
