"""The tables, as the code sees them. The scripts in `migrations/` make them."""

from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, Integer, MetaData, Table, Text, func
from sqlalchemy.dialects.postgresql import JSONB

metadata = MetaData()


def _number(name: str, *, unique: bool = False) -> Column[int]:
    return Column(name, BigInteger, nullable=False, unique=unique)


def _now(name: str) -> Column[object]:
    # clock_timestamp() and not now(): now() is when the transaction began, which can be before a step we waited for.
    return Column(name, DateTime(timezone=True), nullable=False, server_default=func.clock_timestamp())


notices = Table(
    "notices",
    metadata,
    Column("id", BigInteger, primary_key=True),
    _number("message_number", unique=True),
    Column("topic", Text, nullable=False),
    _number("conversation_number"),
    Column("customer_number", Text),
    _now("received_at"),
)

jobs = Table(
    "jobs",
    metadata,
    Column("id", BigInteger, primary_key=True),
    Column("notice_id", BigInteger, ForeignKey("notices.id"), nullable=False, unique=True),
    _number("conversation_number"),
    Column("state", Text, nullable=False, server_default="waiting"),
    Column("tries", Integer, nullable=False, server_default="0"),
    _now("not_before"),
    Column("held_until", DateTime(timezone=True)),
)

steps = Table(
    "steps",
    metadata,
    Column("id", BigInteger, primary_key=True),
    _number("conversation_number"),
    Column("kind", Text, nullable=False),
    _now("at"),
    Column("details", JSONB, nullable=False, server_default="{}"),
)
