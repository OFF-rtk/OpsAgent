"""Reads what differs between places (addresses, keys) from the environment (D-068)."""

import os
from collections.abc import Mapping
from dataclasses import dataclass

from sqlalchemy import URL


class SettingsError(Exception):
    """A setting is missing or unusable. The text names the setting and never shows a value."""


@dataclass(frozen=True)
class Settings:
    database_url: URL


def load_settings(environment: Mapping[str, str] = os.environ) -> Settings:
    raise NotImplementedError
