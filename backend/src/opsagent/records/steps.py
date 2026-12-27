"""A conversation's story: one row for each thing that happened (FR-009). Never put a text of a message in one."""

from collections.abc import Sequence
from datetime import datetime
from typing import NamedTuple

from sqlalchemy import Connection, insert, select

from opsagent.records.tables import steps


class Step(NamedTuple):
    at: datetime
    kind: str
    details: dict[str, object]


def add(connection: Connection, conversation: int, kind: str, **details: int | str) -> None:
    connection.execute(insert(steps).values(conversation_number=conversation, kind=kind, details=details))


def of_conversation(connection: Connection, conversation: int) -> Sequence[Step]:
    query = select(steps.c.at, steps.c.kind, steps.c.details).where(steps.c.conversation_number == conversation)
    return [Step(*row) for row in connection.execute(query.order_by(steps.c.id))]
