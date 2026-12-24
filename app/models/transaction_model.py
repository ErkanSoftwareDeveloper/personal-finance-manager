from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String, DECIMAL, ForeignKey, Enum

from app.db.database import Base


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Transaction(Base):
    __tablename__ = "transactions"

    transaction_id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=False
    )

    amount = Column(DECIMAL(10, 2), nullable=False)

    transaction_type = Column(
        Enum("income", "expense", name="transaction_type"),
        nullable=False
    )

    category = Column(String(50))

    # UTC. Empty for rows stored before this column existed.
    created_at = Column(DateTime, nullable=True, default=_utc_now)
