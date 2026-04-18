from uuid import uuid4

import jwt
import pytest

from app.infrastructure.auth.jwt import (
    create_access_token,
    create_refresh_token,
    decode_token,
)


class TestJWT:
    def test_access_token_contains_user_id(self) -> None:
        user_id = uuid4()
        token = create_access_token(user_id)
        payload = decode_token(token)
        assert payload["sub"] == str(user_id)
        assert payload["type"] == "access"

    def test_refresh_token_type_is_refresh(self) -> None:
        user_id = uuid4()
        token = create_refresh_token(user_id)
        payload = decode_token(token)
        assert payload["type"] == "refresh"

    def test_access_and_refresh_tokens_differ(self) -> None:
        user_id = uuid4()
        access = create_access_token(user_id)
        refresh = create_refresh_token(user_id)
        assert access != refresh

    def test_tampered_token_raises(self) -> None:
        with pytest.raises(jwt.PyJWTError):
            decode_token("invalid.token.value")
