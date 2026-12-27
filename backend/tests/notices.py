"""Notices as Chatwoot sends them, made from the ones recorded in `trials/chatwoot/examples/`."""

import hashlib
import hmac
import json
import time
from pathlib import Path
from typing import Any

from conftest import SECRET
from fastapi.testclient import TestClient

EXAMPLES = Path(__file__).resolve().parents[2] / "trials/chatwoot/examples"
ADDRESS = "/webhooks/chatwoot"


def example(name: str) -> dict[str, Any]:
    return json.loads((EXAMPLES / f"{name}.json").read_text(encoding="utf-8"))


def customer_message(message: int = 101, conversation: int = 7, **changes: Any) -> bytes:
    notice: dict[str, Any] = {**example("notice-customer-message"), "id": message, **changes}
    notice["conversation"] = notice["conversation"] | {"id": conversation}
    return json.dumps(notice).encode()


def headers(raw: bytes, secret: str = SECRET, at: float | None = None) -> dict[str, str]:
    signed_at = str(int(time.time() if at is None else at))
    signature = hmac.new(secret.encode(), signed_at.encode() + b"." + raw, hashlib.sha256).hexdigest()
    return {"X-Chatwoot-Timestamp": signed_at, "X-Chatwoot-Signature": f"sha256={signature}"}


def send(client: TestClient, raw: bytes) -> int:
    return client.post(ADDRESS, content=raw, headers=headers(raw)).status_code
