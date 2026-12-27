import os
from collections.abc import Mapping
from dataclasses import dataclass

from fastapi import FastAPI


class SettingsError(Exception):
    pass


@dataclass(frozen=True)
class Settings:
    chatwoot_url: str
    website_token: str
    identity_secret: str


def load_settings(environment: Mapping[str, str] = os.environ) -> Settings:
    raise NotImplementedError


def create_app(environment: Mapping[str, str] = os.environ) -> FastAPI:
    return FastAPI()
