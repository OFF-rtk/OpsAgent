"""Chatwoot's notices: is it really from Chatwoot, and what does it say (D-100, docs/integrations/chatwoot.md)."""

import hashlib
import hmac
import json
from typing import Any, cast

from opsagent.adapters.helpdesk.base import Notice, Skipped

OLDEST = 300  # seconds: an older notice may be a copy that someone sends again
LARGEST_NUMBER = 2**63 - 1  # the database's limit


def verify(raw: bytes, time: str | None, signature: str | None, secret: str, now: float) -> bool:
    """Chatwoot signs the time and the exact bytes it sends: HMAC-SHA256 over `<time>.<bytes>`, as `sha256=<hex>`."""
    if not time or not signature:
        return False
    expected = "sha256=" + hmac.new(secret.encode(), time.encode() + b"." + raw, hashlib.sha256).hexdigest()
    # compare_digest takes the same time wherever the first difference is, so the time taken tells a forger nothing.
    if not hmac.compare_digest(expected.encode(), signature.encode()):
        return False
    try:
        return now - int(time) <= OLDEST
    except ValueError:
        return False


def parse(raw: bytes) -> Notice | Skipped:
    """Call only after `verify`. Takes the numbers and leaves every text behind."""
    try:
        body: object = json.loads(raw)
    except ValueError, RecursionError:
        return Skipped.UNREADABLE
    if not isinstance(body, dict):
        return Skipped.UNREADABLE
    notice = cast(dict[str, Any], body)
    topic = notice.get("event")
    # A private note or an automatic message is not a customer writing. "incoming" is the customer's side only.
    if topic != "message_created" or notice.get("message_type") != "incoming" or notice.get("private"):
        return Skipped.NOT_FOR_US
    message = _number(notice.get("id"))
    conversation = _number(_field(notice.get("conversation"), "id"))
    if message is None or conversation is None:
        return Skipped.UNREADABLE
    customer = _field(notice.get("sender"), "identifier")
    return Notice(message, topic, conversation, customer if isinstance(customer, str) else None)


def _field(value: object, name: str) -> object:
    return cast(dict[str, Any], value).get(name) if isinstance(value, dict) else None


def _number(value: object) -> int | None:
    # type() and not isinstance(): in Python `True` is an int too.
    return value if type(value) is int and 0 < value <= LARGEST_NUMBER else None
