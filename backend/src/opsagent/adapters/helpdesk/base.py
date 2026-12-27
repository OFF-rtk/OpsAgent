"""What any helpdesk's notice comes down to."""

from dataclasses import dataclass
from enum import Enum, auto


@dataclass(frozen=True)
class Notice:
    """A customer wrote. Only numbers: the text is not kept (D-093, FR-010)."""

    message_number: int
    topic: str
    conversation_number: int
    customer_number: str | None  # the number our own server signed for the chat window (D-015)


class Skipped(Enum):
    NOT_FOR_US = auto()  # about something else than a customer's message
    UNREADABLE = auto()
