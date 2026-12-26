"""Starts Chatwoot on this computer and writes its keys into `.env`. Safe to run again. More: README.md beside this file.

It never prints a key, and never changes a value that `.env` already holds.
"""

import json
import os
import secrets
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV = HERE.parent / ".env"
STAFF_EMAIL = "sam@example.com"
# Where OpsAgent listens, as seen from Chatwoot's containers.
NOTICES_TO = "http://host.docker.internal:8000/webhooks/chatwoot"

# What `.env` holds, in the order of `.env.example`.
NAMES = [
    "CHATWOOT_URL",
    "CHATWOOT_ACCOUNT_ID",
    "CHATWOOT_READER_TOKEN",
    "CHATWOOT_BOT_TOKEN",
    "CHATWOOT_BOT_SECRET",
    "CHATWOOT_WEBSITE_TOKEN",
    "CHATWOOT_IDENTITY_SECRET",
    "CHATWOOT_SECRET_KEY_BASE",
    "CHATWOOT_STAFF_PASSWORD",
    "DATABASE_URL",
]


def read_env(path: Path) -> dict[str, str]:
    found = {}
    if path.is_file():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            name, equals, value = line.partition("=")
            if equals and not name.lstrip().startswith("#"):
                found[name.strip()] = value.strip().strip("\"'")
    return found


def fill_env(path: Path, values: dict[str, str]) -> list[str]:
    """Adds what is missing and returns the names. A line that already has a value stays as it is."""
    present = read_env(path)
    missing = {name: value for name, value in values.items() if not present.get(name)}
    if not missing:
        return []
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    added = list(missing)
    for number, line in enumerate(lines):
        name, equals, _ = line.partition("=")
        if equals and name.strip() in missing:
            lines[number] = f"{name.strip()}={missing.pop(name.strip())}"
    lines += [f"{name}={value}" for name, value in missing.items()]
    # Written beside it first: a stop halfway must not leave half a file. Only the owner may read it.
    draft = path.with_name(path.name + ".new")
    draft.unlink(missing_ok=True)
    with os.fdopen(os.open(draft, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")
    draft.replace(path)
    return added


def check_same(path: Path, values: dict[str, str]) -> None:
    present = read_env(path)
    other = [name for name, value in values.items() if present.get(name) and present[name] != value]
    if other:
        raise SystemExit(
            f"{path} holds other values than this Chatwoot for: {', '.join(other)}.\n"
            "They are probably from a Chatwoot whose data was removed. Delete these lines, then start again."
        )


def without_keys(text: str, keys: list[str]) -> str:
    for key in filter(None, keys):
        text = text.replace(key, "[key]")
    return text


def compose(*arguments: str, **options) -> subprocess.CompletedProcess:
    command = ["docker", "compose", "--env-file", str(ENV), "--file", str(HERE / "compose.yaml"), *arguments]
    return subprocess.run(command, text=True, **options)


def seed(staff_password: str) -> dict[str, str]:
    given = {
        "company": "Demo Company",
        "inbox": "Chat window",
        "staff_email": STAFF_EMAIL,
        "staff_password": staff_password,
        "notices_to": NOTICES_TO,
    }
    # Through standard input, not as an argument: every program on this computer can read arguments.
    script = f"INPUT = JSON.parse({json.dumps(json.dumps(given))})\n" + (HERE / "seed.rb").read_text(encoding="utf-8")
    done = compose(
        "exec", "--no-TTY", "rails", "bundle", "exec", "rails", "runner", "-", input=script, capture_output=True
    )
    result = next((line[7:] for line in done.stdout.splitlines() if line.startswith("RESULT ")), None)
    if done.returncode or not result:
        reason = "\n".join(done.stderr.splitlines()[:8])
        raise SystemExit("Chatwoot did not accept the setup:\n" + without_keys(reason, [staff_password]))
    return {name: str(value) for name, value in json.loads(result).items()}


def main() -> None:
    fill_env(
        ENV,
        {
            "CHATWOOT_URL": "http://localhost:3000",
            "CHATWOOT_SECRET_KEY_BASE": secrets.token_hex(64),
            "CHATWOOT_STAFF_PASSWORD": f"Aa1!{secrets.token_hex(12)}",  # Chatwoot asks for all four kinds of characters
            "DATABASE_URL": "postgresql://opsagent:local-only@127.0.0.1:5432/opsagent",  # as in the main compose.yaml
        },
    )
    print("Starting Chatwoot. The first time takes a few minutes: it downloads about 1 GB.", flush=True)
    if compose("up", "--detach", "--wait", "rails", "sidekiq").returncode:
        raise SystemExit("Chatwoot did not start. The lines above say which part.")
    values = seed(read_env(ENV)["CHATWOOT_STAFF_PASSWORD"])
    check_same(ENV, values)
    added = fill_env(ENV, values)
    print(f"Added to {ENV}: {', '.join(added)}" if added else f"{ENV} already had everything.")
    print(
        f"Chatwoot runs. The inbox: http://localhost:3000, as {STAFF_EMAIL}. The password is in .env, as "
        "CHATWOOT_STAFF_PASSWORD."
    )


if __name__ == "__main__":
    sys.exit(main())
