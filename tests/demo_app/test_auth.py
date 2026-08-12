from datetime import timedelta

import jwt
import pytest

from apps.demo_app.main import (
    ALGORITHM,
    SECRET_KEY,
    create_access_token,
    hash_password,
    verify_password,
)


@pytest.mark.unit
def test_password_hashing():
    password = "MySecurePassword123"
    hashed = hash_password(password)

    assert hashed != password
    assert len(hashed) > 0
    assert verify_password(password, hashed) is True
    assert verify_password("wrongpassword", hashed) is False


@pytest.mark.unit
def test_jwt_token_generation():
    data = {"sub": "test@example.com", "role": "admin"}
    token = create_access_token(data, expires_delta=timedelta(minutes=10))

    assert isinstance(token, str)
    assert len(token) > 0

    # Decode and verify payload
    decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    assert decoded["sub"] == "test@example.com"
    assert decoded["role"] == "admin"
    assert "exp" in decoded


@pytest.mark.unit
def test_jwt_token_expiration():
    data = {"sub": "test@example.com"}
    # Token that is expired (offset by -5 minutes)
    token = create_access_token(data, expires_delta=timedelta(minutes=-5))

    with pytest.raises(jwt.ExpiredSignatureError):
        jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
