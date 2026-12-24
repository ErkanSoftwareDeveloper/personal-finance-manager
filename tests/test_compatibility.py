"""Stored hashes and issued tokens must survive a change of auth libraries."""

import os

import pytest

os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("SECRET_KEY", "local-test-only")

from app.core.security import hash_password, verify_password

# Generated with passlib 1.7.4 and bcrypt 4.0.1.
PASSLIB_HASHES = [
    ("correct horse", "$2b$12$ivwDK2DF9DgqcUguPnSulucBCls98dazsbMbpIB9gogRSODBM1Rle"),
    ("p" * 90, "$2b$12$z3/hHEqmv4/fjn8glCoRHO7uKWGUjdqme3fIDfemHLVU7ZEUYL.3y"),
]


@pytest.mark.parametrize(("password", "stored"), PASSLIB_HASHES)
def test_existing_hashes_still_verify(password, stored):
    assert verify_password(password, stored)
    assert not verify_password("wrong", stored)


def test_long_passwords_can_still_be_registered():
    password = "é" * 100
    assert verify_password(password, hash_password(password))
