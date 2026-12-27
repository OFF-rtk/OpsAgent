"""A customer's notice becomes a saved notice with one job (FR-001, FR-003)."""

from sqlalchemy import Engine, insert
from sqlalchemy.dialects.postgresql import insert as postgres_insert

from opsagent.adapters.helpdesk.base import Notice
from opsagent.records import steps
from opsagent.records.tables import jobs, notices


def receive(engine: Engine, notice: Notice) -> None:
    """All in one transaction: when this returns, everything is saved; when it raises, nothing is."""
    with engine.begin() as connection:
        # The unique message number decides what a repeat is, also when two arrive at the same moment: the second
        # insert waits for the first transaction to end, and then does nothing.
        new = connection.execute(
            postgres_insert(notices)
            .values(
                message_number=notice.message_number,
                topic=notice.topic,
                conversation_number=notice.conversation_number,
                customer_number=notice.customer_number,
            )
            .on_conflict_do_nothing(index_elements=[notices.c.message_number])
            .returning(notices.c.id)
        ).scalar_one_or_none()
        if new is not None:
            connection.execute(insert(jobs).values(notice_id=new, conversation_number=notice.conversation_number))
        kind = "notice repeated" if new is None else "notice saved"
        steps.add(connection, notice.conversation_number, kind, message=notice.message_number)
