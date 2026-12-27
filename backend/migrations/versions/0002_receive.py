"""What receiving a notice needs: notices, jobs and steps (plan: what is stored)"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0002"
down_revision = "0001"


def _id() -> sa.Column[int]:
    return sa.Column("id", sa.BigInteger, sa.Identity(always=True), primary_key=True)


def _now(name: str) -> sa.Column[object]:
    return sa.Column(name, sa.DateTime(timezone=True), nullable=False, server_default=sa.func.clock_timestamp())


def upgrade() -> None:
    op.create_table(
        "notices",
        _id(),
        sa.Column("message_number", sa.BigInteger, nullable=False, unique=True),
        sa.Column("topic", sa.Text, nullable=False),
        sa.Column("conversation_number", sa.BigInteger, nullable=False),
        sa.Column("customer_number", sa.Text),
        _now("received_at"),
    )
    op.create_table(
        "jobs",
        _id(),
        sa.Column("notice_id", sa.BigInteger, sa.ForeignKey("notices.id"), nullable=False, unique=True),
        sa.Column("conversation_number", sa.BigInteger, nullable=False),
        sa.Column("state", sa.Text, nullable=False, server_default="waiting"),
        sa.Column("tries", sa.Integer, nullable=False, server_default="0"),
        _now("not_before"),
        sa.Column("held_until", sa.DateTime(timezone=True)),
        sa.CheckConstraint("state IN ('waiting', 'running', 'done', 'failed')", name="jobs_state"),
    )
    op.create_index(
        "jobs_one_running_per_conversation",
        "jobs",
        ["conversation_number"],
        unique=True,
        postgresql_where=sa.text("state = 'running'"),
    )
    op.create_table(
        "steps",
        _id(),
        sa.Column("conversation_number", sa.BigInteger, nullable=False, index=True),
        sa.Column("kind", sa.Text, nullable=False),
        _now("at"),
        sa.Column("details", JSONB, nullable=False, server_default="{}"),
    )
    # A story is only added to. Deleting stays possible, for the deletion by age (D-072).
    op.execute(
        "CREATE FUNCTION refuse_change() RETURNS trigger LANGUAGE plpgsql"
        " AS $$ BEGIN RAISE 'a step is never changed'; END $$"
    )
    op.execute("CREATE TRIGGER steps_never_change BEFORE UPDATE ON steps FOR EACH ROW EXECUTE FUNCTION refuse_change()")


def downgrade() -> None:
    op.drop_table("steps")
    op.execute("DROP FUNCTION refuse_change")
    op.drop_table("jobs")
    op.drop_table("notices")
