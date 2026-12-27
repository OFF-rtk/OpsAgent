"""The connection to PostgreSQL (D-076), and the limit on how long we wait for it."""

import logging
import time
from collections.abc import Generator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any

import psycopg
from psycopg.abc import PQGen
from sqlalchemy import URL, Engine, create_engine, event, text
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)

# The longest one request may wait for the database, all its questions together. With the two limits below it
# stays under the 5 seconds after which Chatwoot gives up and does not try again (D-100).
LONGEST_WAIT = 2.5
CONNECT_LIMIT = 2  # seconds; psycopg's smallest. A connection begun just before the deadline ends at most this later
POOL_LIMIT = 1  # seconds to wait for a free connection, which the deadline cannot interrupt
NO_ANSWER = "The database did not answer in time"

_deadline: ContextVar[float | None] = ContextVar("deadline", default=None)


@contextmanager
def time_limit(seconds: float = LONGEST_WAIT) -> Generator[None]:
    """Everything this code asks the database inside the block is given up when the time is over."""
    token = _deadline.set(time.monotonic() + seconds)
    try:
        yield
    finally:
        _deadline.reset(token)


def _time_left() -> float | None:
    deadline = _deadline.get()
    return None if deadline is None else max(0.0, deadline - time.monotonic())


class _LimitedConnection(psycopg.Connection[Any]):
    """A frozen database cannot enforce its own `statement_timeout`, so the limit is on our side.

    `wait` is where psycopg waits for the server, for every question, the pool's own ones included.
    """

    def wait[RV](self, gen: PQGen[RV], interval: float = 0.1, timeout: float | None = None) -> RV:
        left = _time_left()
        if left is None:
            return super().wait(gen, interval, timeout)
        try:
            return super().wait(gen, interval, left if timeout is None else min(left, timeout))
        except psycopg.OperationalError:
            if _time_left():
                raise
            self.close()  # an answer may still come; this connection must not be used again
            raise psycopg.OperationalError(NO_ANSWER) from None


def connect(url: URL) -> Engine:
    """Opens nothing yet: the first use does.

    `pool_pre_ping` tries a kept connection before using it, so a restart of the database needs no restart here.
    """
    engine = create_engine(
        url, pool_pre_ping=True, pool_timeout=POOL_LIMIT, connect_args={"connect_timeout": CONNECT_LIMIT}
    )

    @event.listens_for(engine, "do_connect")
    def do_connect(dialect: object, record: object, arguments: list[Any], options: dict[str, Any]) -> object:
        if _time_left() == 0:
            raise psycopg.OperationalError(NO_ANSWER)
        return _LimitedConnection.connect(*arguments, **options)

    return engine


def is_reachable(engine: Engine) -> bool:
    try:
        with time_limit(), engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        logger.warning("The database cannot be reached: %s", error)
        return False
    return True
