"""Alembic runs this file for every command that touches the database."""

import logging

from alembic import context

from opsagent.records.database import connect
from opsagent.settings import load_settings

logging.basicConfig()
logging.getLogger("alembic").setLevel(logging.INFO)  # names each script it runs

with connect(load_settings().database_url).connect() as connection:
    context.configure(connection=connection)
    with context.begin_transaction():
        context.run_migrations()
