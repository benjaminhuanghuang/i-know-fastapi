import uuid

import pytest

from app.core.security import (
    InvalidTokenError,
    TokenType,
    create_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_password_hash_roundtrip() -> None:
    password = "correct-horse-battery-staple"
    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong-password", hashed)


def test_token_roundtrip() -> None:
    user_id = uuid.uuid4()
    token = create_token(user_id, TokenType.ACCESS)

    assert decode_token(token, TokenType.ACCESS) == user_id


def test_token_rejects_wrong_type() -> None:
    user_id = uuid.uuid4()
    refresh_token = create_token(user_id, TokenType.REFRESH)

    with pytest.raises(InvalidTokenError):
        decode_token(refresh_token, TokenType.ACCESS)
