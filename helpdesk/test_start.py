"""Tests for starting Chatwoot: no Docker, no network, no real key."""
import re
import stat
from pathlib import Path

import pytest
import start

ROOT = Path(__file__).resolve().parents[1]
COMPOSE = (ROOT / "helpdesk" / "compose.yaml").read_text(encoding="utf-8")
NEW = {"CHATWOOT_BOT_TOKEN": "new-bot", "CHATWOOT_ACCOUNT_ID": "1"}


def test_a_new_env_file_is_only_readable_by_its_owner(tmp_path):
    env = tmp_path / ".env"
    start.fill_env(env, NEW)
    assert start.read_env(env) == NEW
    assert stat.S_IMODE(env.stat().st_mode) == 0o600


def test_an_existing_env_file_keeps_every_line_and_value(tmp_path):
    env = tmp_path / ".env"
    before = "# my notes\nOTHER_KEY='mine = 1'\nCHATWOOT_BOT_TOKEN=already-there\n\nDATABASE_URL=postgresql://mine"
    env.write_text(before, encoding="utf-8")
    added = start.fill_env(env, NEW)
    assert env.read_text(encoding="utf-8").startswith(before + "\n")
    assert start.read_env(env)["CHATWOOT_BOT_TOKEN"] == "already-there"
    assert added == ["CHATWOOT_ACCOUNT_ID"]


def test_an_empty_name_gets_its_value_in_place(tmp_path):
    env = tmp_path / ".env"
    env.write_text("# the bot\nCHATWOOT_BOT_TOKEN=\n# the account\nCHATWOOT_ACCOUNT_ID=\n", encoding="utf-8")
    start.fill_env(env, NEW)
    assert env.read_text(encoding="utf-8") == "# the bot\nCHATWOOT_BOT_TOKEN=new-bot\n# the account\nCHATWOOT_ACCOUNT_ID=1\n"


def test_filling_twice_changes_nothing(tmp_path):
    env = tmp_path / ".env"
    start.fill_env(env, NEW)
    once = env.read_text(encoding="utf-8")
    assert start.fill_env(env, NEW) == []
    assert env.read_text(encoding="utf-8") == once


def test_a_key_in_env_that_chatwoot_does_not_know_stops_and_shows_no_value(tmp_path, capsys):
    """After Chatwoot's data was removed, an old `.env` would fail later in ways that are hard to understand."""
    env = tmp_path / ".env"
    env.write_text("CHATWOOT_BOT_TOKEN=old-SECRET\n", encoding="utf-8")
    with pytest.raises(SystemExit) as stop:
        start.check_same(env, NEW)
    assert "CHATWOOT_BOT_TOKEN" in str(stop.value)
    for value in ["old-SECRET", "new-bot"]:
        assert value not in str(stop.value) + "".join(capsys.readouterr())
    assert env.read_text(encoding="utf-8") == "CHATWOOT_BOT_TOKEN=old-SECRET\n"


def test_an_error_from_chatwoot_shows_no_key():
    text = start.without_keys("failed near abc-SECRET, line 3", ["abc-SECRET", ""])
    assert text == "failed near [key], line 3"


def test_chatwoot_is_reachable_only_from_this_computer():
    ports = re.findall(r'^ +- "([\d.:]+)"$', COMPOSE, re.M)
    assert ports == ["127.0.0.1:3000:3000"]
    assert COMPOSE.count("ports:") == 1
    assert "network_mode" not in COMPOSE


def test_every_image_has_an_exact_version():
    images = re.findall(r"^ +image: (\S+)", COMPOSE, re.M)
    assert len(images) == 3
    assert all(re.search(r":v?\d+\.\d+\.\d+", image) for image in images), images


def test_every_part_has_a_memory_limit_and_together_at_most_4_gb():
    services = re.search(r"^services:\n(.*?)^\S", COMPOSE, re.M | re.S)[1]
    parts = re.split(r"^  (?=\w[\w-]*:\n)", services, flags=re.M)[1:]
    limits = {part.split(":")[0]: int(re.search(r"^    mem_limit: (\d+)m", part, re.M)[1]) for part in parts}
    running = {name: limit for name, limit in limits.items() if name != "prepare"}  # it ends before the others start
    assert len(running) == 4
    assert sum(running.values()) <= 4096


def test_chatwoot_gets_only_its_own_setting_from_env():
    assert "env_file" not in COMPOSE
    assert set(re.findall(r"\$\{(\w+)", COMPOSE)) == {"CHATWOOT_SECRET_KEY_BASE"}


def test_the_env_example_has_every_name_and_no_value():
    lines = [line for line in (ROOT / ".env.example").read_text(encoding="utf-8").splitlines()
             if line and not line.startswith("#")]
    assert {line.split("=")[0] for line in lines} == set(start.NAMES)
    assert all(line.endswith("=") for line in lines)
