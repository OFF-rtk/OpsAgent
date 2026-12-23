"""Reads what differs between places (addresses, keys) from the environment (D-068)."""

import os
from collections.abc import Mapping
from dataclasses import dataclass

from sqlalchemy import URL, make_url
from sqlalchemy.exc import SQLAlchemyError


class SettingsError(Exception):
    """A setting is missing or unusable. The text names the setting and never shows a value."""


@dataclass(frozen=True)
class Settings:
    database_url: URL  # SQLAlchemy's type, because it hides the password when it is printed


def load_settings(environment: Mapping[str, str] = os.environ) -> Settings:
    return Settings(database_url=_database_url(environment))


def _database_url(environment: Mapping[str, str]) -> URL:
    name = "DATABASE_URL"
    value = environment.get(name, "").strip()
    if not value:
        raise SettingsError(f"{name} is missing or empty")
    try:
        url = make_url(value)
        if url.drivername != "postgresql":
            raise ValueError
    except ValueError, SQLAlchemyError:
        # "from None" leaves the original error out of the traceback: it can repeat a part of the password.
        raise SettingsError(f"{name} is not an address like postgresql://user:password@host:5432/name") from None
    return url
