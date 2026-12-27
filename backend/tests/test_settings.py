"""A part refuses to start without its settings, and says which one, never a value (US4/AS3, FR-012)."""

import os
import subprocess
import sys

import pytest

from opsagent.settings import SettingsError, load_api_settings, load_settings

NEEDED = {"DATABASE_URL": "postgresql://user:s3cret@db.example/opsagent"}


def test_settings_come_from_the_environment():
    url = load_settings(NEEDED).database_url
    assert (url.username, url.password, url.host, url.database) == ("user", "s3cret", "db.example", "opsagent")


@pytest.mark.parametrize("name", NEEDED)
@pytest.mark.parametrize("empty", [None, "", "  "])
def test_a_missing_or_empty_setting_is_named(name: str, empty: str | None):
    environment = {key: value for key, value in NEEDED.items() if key != name}
    if empty is not None:
        environment[name] = empty
    with pytest.raises(SettingsError, match=name):
        load_settings(environment)


@pytest.mark.parametrize(
    "value",
    [
        "s3cret",
        "mysql://user:s3cret@db.example/opsagent",
        "postgres://user:s3cret@db.example/opsagent",
        "postgresql://user:p@ss:s3cret@db.example/opsagent",  # SQLAlchemy's own error repeats a part of this password
    ],
)
def test_an_unusable_address_is_named_and_not_shown(value: str):
    with pytest.raises(SettingsError, match="DATABASE_URL") as caught:
        load_settings({"DATABASE_URL": value})
    assert "s3cret" not in str(caught.value)
    assert caught.value.__cause__ is None and caught.value.__suppress_context__, "a traceback would show the original"


def test_printing_the_settings_hides_the_password():
    assert "s3cret" not in repr(load_settings(NEEDED))


@pytest.mark.parametrize("value", [None, "postgresql://user:p@ss:s3cret@db.example/opsagent"])
def test_the_api_does_not_start_and_its_output_names_the_setting(value: str | None):
    environment = {key: text for key, text in os.environ.items() if key != "DATABASE_URL"} | {"OTHER_KEY": "0th3r"}
    if value is not None:
        environment["DATABASE_URL"] = value
    command = [sys.executable, "-m", "uvicorn", "--factory", "opsagent.api:create_app", "--port", "0"]
    try:
        done = subprocess.run(command, env=environment, capture_output=True, text=True, timeout=20)
    except subprocess.TimeoutExpired:
        pytest.fail("the API started")
    assert done.returncode != 0
    output = done.stdout + done.stderr
    assert "DATABASE_URL" in output
    assert "s3cret" not in output and "0th3r" not in output


API_NEEDS = NEEDED | {"CHATWOOT_BOT_SECRET": "n0tice-s3cret"}


def test_the_api_also_needs_the_signing_secret():
    assert load_api_settings(API_NEEDS).chatwoot_bot_secret == "n0tice-s3cret"


@pytest.mark.parametrize("name", API_NEEDS)
@pytest.mark.parametrize("empty", [None, "", "  "])
def test_a_missing_setting_of_the_api_is_named(name: str, empty: str | None):
    environment = {key: value for key, value in API_NEEDS.items() if key != name}
    if empty is not None:
        environment[name] = empty
    with pytest.raises(SettingsError, match=name) as caught:
        load_api_settings(environment)
    assert "s3cret" not in str(caught.value)


def test_printing_the_api_settings_hides_the_secret():
    assert "s3cret" not in repr(load_api_settings(API_NEEDS))
