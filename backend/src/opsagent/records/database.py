"""The connection to PostgreSQL (D-076)."""

import logging

from sqlalchemy import URL, Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)


def connect(url: URL) -> Engine:
    """Opens nothing yet: the first use does.

    `pool_pre_ping` tries a kept connection before using it, so a restart of the database needs no restart here.
    """
    return create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 3})


def is_reachable(engine: Engine) -> bool:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        logger.warning("The database cannot be reached: %s", error)
        return False
    return True
