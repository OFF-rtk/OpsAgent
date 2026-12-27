"""The story of one conversation, in order (FR-009). Run: `python -m opsagent.story <conversation>`."""

import sys
from datetime import UTC

from sqlalchemy.exc import SQLAlchemyError

from opsagent.records import steps
from opsagent.records.database import connect
from opsagent.settings import load_settings

USAGE = "Usage: python -m opsagent.story <conversation>   (the conversation's number, as Chatwoot shows it)"


def main(arguments: list[str]) -> int:
    if len(arguments) != 1 or not arguments[0].isdecimal():
        print(USAGE, file=sys.stderr)
        return 2
    conversation = int(arguments[0])
    try:
        with connect(load_settings().database_url).connect() as connection:
            story = steps.of_conversation(connection, conversation)
    except SQLAlchemyError as error:
        print(f"The database could not be read: {error}", file=sys.stderr)
        return 1
    if not story:
        print(f"Nothing is known about conversation {conversation}.")
        return 0
    print(f"Conversation {conversation}")
    for step in story:
        details = "  ".join(f"{name} {value}" for name, value in step.details.items())
        print(f"{step.at.astimezone(UTC):%Y-%m-%d %H:%M:%S} UTC  {step.kind:<16} {details}".rstrip())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
