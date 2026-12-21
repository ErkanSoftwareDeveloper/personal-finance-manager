import os
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("SECRET_KEY", "local-test-only")

from app import models
from app.db.crud import get_balance
from app.db.database import Base


@pytest.fixture
def db():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all([
            models.User(user_id=1, username="alice", password_hash="unused"),
            models.User(user_id=2, username="bob", password_hash="unused"),
        ])
        session.commit()
        yield session
    engine.dispose()


@pytest.mark.parametrize(
    ("entries", "expected"),
    [
        ([], "0.00"),
        ([("expense", "4.01")], "-4.01"),
        ([("income", "0.10"), ("income", "0.20")], "0.30"),
        ([("income", "19.99"), ("expense", "19.99")], "0.00"),
        ([("income", "2500.00"), ("expense", "120.50")], "2379.50"),
    ],
)
def test_balance_is_decimal_and_scoped_to_user(db, entries, expected):
    db.add(models.Transaction(
        user_id=2, transaction_type="income", amount=Decimal("1000.00")
    ))
    for kind, amount in entries:
        db.add(models.Transaction(
            user_id=1, transaction_type=kind, amount=Decimal(amount)
        ))
    db.commit()

    balance = get_balance(db, 1)
    assert isinstance(balance, Decimal)
    assert balance == Decimal(expected)
    assert get_balance(db, 2) == Decimal("1000.00")
