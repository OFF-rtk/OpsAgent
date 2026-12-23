"""The API process. Start: `uv run uvicorn --factory opsagent.api:create_app`."""

from fastapi import FastAPI, Response, status

from opsagent.records.database import connect, is_reachable
from opsagent.settings import load_settings


def create_app() -> FastAPI:
    """A function, not a ready-made `app`: settings are checked when the API starts, not when a file is imported."""
    engine = connect(load_settings().database_url)
    app = FastAPI(title="OpsAgent")

    @app.get("/health")
    def health(response: Response) -> dict[str, str]:
        if is_reachable(engine):
            return {"status": "ok"}
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "not ready"}

    return app
