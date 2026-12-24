import pytest

from app import main, models
from app.core.security import hash_password
from tests.test_transactions_api import client  # noqa: F401


@pytest.fixture(autouse=True)
def fresh_limiter():
    main.login_limiter.reset()


def test_repeated_failures_are_refused(client):
    form = {"username": "nobody", "password": "wrong"}
    for _ in range(5):
        assert client.post("/login", data=form).status_code == 401
    response = client.post("/login", data=form)
    assert response.status_code == 429
    assert int(response.headers["retry-after"]) > 0


def test_existing_short_password_still_signs_in(client):
    session = next(main.app.dependency_overrides[main.get_db]())
    session.add(models.User(username="veteran", password_hash=hash_password("old1")))
    session.commit()
    form = {"username": "veteran", "password": "old1"}
    assert client.post("/login", data=form).status_code == 200


@pytest.mark.parametrize("password", ["short-pass1", "aaaaaaaaaaaaaaaa", "Newperson-2026!"])
def test_weak_new_passwords_are_rejected(client, password):
    payload = {"username": "newperson", "password": password}
    assert client.post("/register", json=payload).status_code == 422
