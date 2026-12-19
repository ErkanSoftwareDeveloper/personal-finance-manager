import os

os.environ.setdefault("SECRET_KEY", "test-only-secret-key")
os.environ.setdefault("DATABASE_URL", "mysql+pymysql://test:test@localhost/test")

from app.core.security import create_access_token, decode_access_token
from app.core.security import hash_password, verify_password


def test_password_hash_round_trip():
    password = "test-password"
    password_hash = hash_password(password)

    assert password_hash != password
    assert verify_password(password, password_hash)
    assert not verify_password("wrong-password", password_hash)


def test_access_token_round_trip():
    token = create_access_token({"sub": "1"})
    payload = decode_access_token(token)

    assert payload is not None
    assert payload["sub"] == "1"


def test_invalid_access_token_returns_none():
    assert decode_access_token("not-a-valid-token") is None
