import os

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("SECRET_KEY", "local-test-only")

from app import main, models
from app.db.database import Base
from app.schemas.user_schema import UserRegister


@pytest.fixture
def db(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'registration.db'}")
    Base.metadata.create_all(engine)
    try:
        with Session(engine) as session:
            yield session
    finally:
        engine.dispose()


def test_registration_loses_race_to_another_session(db, monkeypatch):
    data = UserRegister(username="alice", password="sample-password")

    def concurrent_registration(_):
        # The initial lookup has already completed when hashing starts.
        with Session(db.get_bind()) as other:
            main.crud.create_user(other, data.username, "first")
        return "second"

    monkeypatch.setattr(main, "hash_password", concurrent_registration)
    with pytest.raises(HTTPException) as error:
        main.register_user(data, db)

    assert error.value.status_code == 400
    assert error.value.detail == "Username already exists"
    assert db.query(models.User).one().password_hash == "first"


def test_unrelated_integrity_error_is_not_a_duplicate(db, monkeypatch):
    # Exercise a real NOT NULL failure, leaving no competing username.
    monkeypatch.setattr(main, "hash_password", lambda _: None)
    with pytest.raises(IntegrityError):
        main.register_user(UserRegister(username="alice", password="sample-password"), db)
    assert db.query(models.User).count() == 0
