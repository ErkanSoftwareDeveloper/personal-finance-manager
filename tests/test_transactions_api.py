import os
from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("SECRET_KEY", "local-test-only")

from app import main, models
from app.db.database import Base


@pytest.fixture
def client():
    # CI points this at a MySQL database upgraded from the previous schema.
    url = os.environ.get("MYSQL_TEST_URL")
    if url:
        engine = create_engine(url)
    else:
        engine = create_engine(
            "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
        )
        Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)

    def override_db():
        with sessions() as session:
            yield session

    main.app.dependency_overrides[main.get_db] = override_db
    yield TestClient(main.app)
    main.app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def account(client):
    credentials = {"username": f"user-{os.urandom(6).hex()}", "password": "sample-password"}
    assert client.post("/register", json=credentials).status_code == 200
    token = client.post("/login", data=credentials).json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"


def add(client, amount):
    response = client.post(
        "/transactions",
        json={"amount": amount, "transaction_type": "income", "category": "test"},
    )
    assert response.status_code == 201
    return response.json()


def test_transactions_record_when_they_were_created(client, account):
    created = add(client, "10.00")
    assert datetime.fromisoformat(created["created_at"])
    [listed] = client.get("/transactions").json()
    assert listed["created_at"] == created["created_at"]


def test_transaction_list_is_paginated(client, account):
    ids = [add(client, "1.00")["transaction_id"] for _ in range(3)]

    def listed(query=""):
        return [row["transaction_id"] for row in client.get(f"/transactions{query}").json()]

    assert listed() == ids
    assert listed("?limit=1&offset=1") == ids[1:2]
    assert client.get("/transactions?limit=1001").status_code == 422
    assert client.get("/transactions?offset=-1").status_code == 422
