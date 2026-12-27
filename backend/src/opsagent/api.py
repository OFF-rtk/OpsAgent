"""The API process. Start: `uv run uvicorn --factory opsagent.api:create_app`."""

import logging
import time
from typing import Annotated

from fastapi import Depends, FastAPI, Header, Request, Response, status
from sqlalchemy.exc import SQLAlchemyError

from opsagent.adapters.helpdesk.base import Skipped
from opsagent.adapters.helpdesk.chatwoot_notices import parse, verify
from opsagent.records.database import connect, is_reachable, time_limit
from opsagent.settings import load_api_settings
from opsagent.tickets.receive import receive

logger = logging.getLogger(__name__)


async def _raw_body(request: Request) -> bytes:
    """The exact bytes: the signature is over them, so they are checked before anything reads them as JSON."""
    return await request.body()


def create_app() -> FastAPI:
    """A function, not a ready-made `app`: settings are checked when the API starts, not when a file is imported."""
    settings = load_api_settings()
    engine = connect(settings.database_url)
    app = FastAPI(title="OpsAgent")

    @app.get("/health")
    def health(response: Response) -> dict[str, str]:
        if is_reachable(engine):
            return {"status": "ok"}
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "not ready"}

    @app.post("/webhooks/chatwoot")
    def chatwoot_notice(
        raw: Annotated[bytes, Depends(_raw_body)],
        x_chatwoot_timestamp: Annotated[str | None, Header()] = None,
        x_chatwoot_signature: Annotated[str | None, Header()] = None,
    ) -> Response:
        if not verify(raw, x_chatwoot_timestamp, x_chatwoot_signature, settings.chatwoot_bot_secret, time.time()):
            logger.warning("A notice was refused: its signature is missing, wrong or too old")
            return Response(status_code=status.HTTP_401_UNAUTHORIZED)
        notice = parse(raw)
        if notice is Skipped.UNREADABLE:
            logger.warning("A signed notice could not be read, and was not saved")
        if isinstance(notice, Skipped):
            return Response(status_code=status.HTTP_200_OK)
        try:
            with time_limit():
                receive(engine, notice)
        except SQLAlchemyError as error:
            # 500 and no other: it is the answer after which Chatwoot tries again (D-100).
            logger.error("Message %s could not be saved: %s", notice.message_number, error)
            return Response(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response(status_code=status.HTTP_200_OK)

    return app
