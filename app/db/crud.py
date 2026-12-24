from decimal import Decimal

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app import models


def create_user(db: Session, username: str, password_hash: str):
    user = models.User(
        username=username,
        password_hash=password_hash
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(
        models.User.user_id == user_id
    ).first()


def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(
        models.User.username == username
    ).first()


def create_transaction(
    db: Session, user_id: int, amount: Decimal, category: str, transaction_type: str
):
    transaction = models.Transaction(
        user_id=user_id,
        amount=amount,
        category=category,
        transaction_type=transaction_type
    )

    db.add(transaction)
    db.commit()
    db.refresh(transaction)

    return transaction


def get_balance(db: Session, user_id: int) -> Decimal:
    transaction = models.Transaction
    signed_amount = case(
        (transaction.transaction_type == "income", transaction.amount),
        (transaction.transaction_type == "expense", -transaction.amount),
        else_=0,
    )
    total = db.scalar(
        select(func.sum(signed_amount)).where(transaction.user_id == user_id)
    )
    return Decimal("0.00") if total is None else total


def get_transactions(db: Session, user_id: int, limit: int, offset: int):
    return (
        db.query(models.Transaction)
        .filter(models.Transaction.user_id == user_id)
        .order_by(models.Transaction.transaction_id)
        .limit(limit)
        .offset(offset)
        .all()
    )
