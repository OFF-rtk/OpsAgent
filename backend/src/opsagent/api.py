"""The API process. Start: `uv run uvicorn --factory opsagent.api:create_app`."""

from fastapi import FastAPI


def create_app() -> FastAPI:
    return FastAPI(title="OpsAgent")
