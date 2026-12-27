"""The demo app refuses to start without its settings, and says which one, never a value (US4/AS3, FR-012)."""

import os
import subprocess
import sys

import pytest
from conftest import SETTINGS

from demo_app.main import SettingsError, load_settings


def without(name: str, empty: str | None) -> dict[str, str]:
    environment = {key: value for key, value in SETTINGS.items() if key != name}
    return environment if empty is None else environment | {name: empty}


def test_settings_come_from_the_environment():
    settings = load_settings(SETTINGS | {"CHATWOOT_URL": "http://helpdesk.example:3000/"})
    assert settings.chatwoot_url == "http://helpdesk.example:3000"
    assert settings.website_token == "website-token-1"
    assert settings.identity_secret == "s3cret-identity"


@pytest.mark.parametrize("name", SETTINGS)
@pytest.mark.parametrize("empty", [None, "", "  "])
def test_a_missing_or_empty_setting_is_named_and_no_value_is_shown(name: str, empty: str | None):
    with pytest.raises(SettingsError, match=name) as caught:
        load_settings(without(name, empty))
    assert not any(value in str(caught.value) for value in SETTINGS.values())


def test_printing_the_settings_hides_the_secret():
    assert "s3cret" not in repr(load_settings(SETTINGS))


@pytest.mark.parametrize("name", SETTINGS)
def test_the_app_does_not_start_and_its_output_names_the_setting(name: str):
    environment = {key: value for key, value in os.environ.items() if key not in SETTINGS} | without(name, None)
    command = [sys.executable, "-m", "uvicorn", "--factory", "demo_app.main:create_app", "--port", "0"]
    try:
        done = subprocess.run(command, env=environment, capture_output=True, text=True, timeout=20)
    except subprocess.TimeoutExpired:
        pytest.fail("the app started")
    assert done.returncode != 0
    output = done.stdout + done.stderr
    assert name in output
    assert "s3cret" not in output
