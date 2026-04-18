from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from app.application.use_cases.auth import LoginUseCase, RefreshTokenUseCase, TokenPair
from app.domain.entities.user import User
from app.domain.exceptions import InactiveUserError, InvalidCredentialsError
from app.infrastructure.auth.bcrypt_password_hasher import BcryptPasswordHasher
from app.infrastructure.auth.jwt import create_access_token, create_refresh_token
from app.infrastructure.auth.password import hash_password
from app.infrastructure.auth.token_service import JwtTokenService


def make_user(is_active: bool = True) -> User:
    return User(
        id=uuid4(),
        email="test@example.com",
        password_hash=hash_password("CorrectPassword1!"),
        full_name="Test User",
        is_active=is_active,
    )


_hasher = BcryptPasswordHasher()
_tokens = JwtTokenService()


class TestLoginUseCase:
    async def test_returns_token_pair_on_success(self) -> None:
        user = make_user()
        repo = AsyncMock()
        repo.get_by_email.return_value = user

        result = await LoginUseCase(repo, _hasher, _tokens).execute(
            "test@example.com", "CorrectPassword1!"
        )

        assert isinstance(result, TokenPair)
        assert result.token_type == "bearer"
        assert result.access_token
        assert result.refresh_token

    async def test_raises_on_wrong_password(self) -> None:
        user = make_user()
        repo = AsyncMock()
        repo.get_by_email.return_value = user

        with pytest.raises(InvalidCredentialsError):
            await LoginUseCase(repo, _hasher, _tokens).execute(
                "test@example.com", "WrongPassword!"
            )

    async def test_raises_on_unknown_email(self) -> None:
        repo = AsyncMock()
        repo.get_by_email.return_value = None

        with pytest.raises(InvalidCredentialsError):
            await LoginUseCase(repo, _hasher, _tokens).execute(
                "nobody@example.com", "any"
            )

    async def test_raises_on_inactive_user(self) -> None:
        user = make_user(is_active=False)
        repo = AsyncMock()
        repo.get_by_email.return_value = user

        with pytest.raises(InactiveUserError):
            await LoginUseCase(repo, _hasher, _tokens).execute(
                "test@example.com", "CorrectPassword1!"
            )


class TestRefreshTokenUseCase:
    async def test_returns_new_token_pair(self) -> None:
        user = make_user()
        repo = AsyncMock()
        repo.get_by_id.return_value = user
        refresh_token = create_refresh_token(user.id)

        result = await RefreshTokenUseCase(repo, _tokens).execute(refresh_token)

        assert isinstance(result, TokenPair)
        assert result.access_token

    async def test_raises_on_invalid_token(self) -> None:
        repo = AsyncMock()

        with pytest.raises(InvalidCredentialsError):
            await RefreshTokenUseCase(repo, _tokens).execute("garbage.token.value")

    async def test_raises_when_using_access_token(self) -> None:
        user = make_user()
        repo = AsyncMock()
        repo.get_by_id.return_value = user
        access_token = create_access_token(user.id)

        with pytest.raises(InvalidCredentialsError):
            await RefreshTokenUseCase(repo, _tokens).execute(access_token)

    async def test_raises_when_user_not_found(self) -> None:
        user = make_user()
        repo = AsyncMock()
        repo.get_by_id.return_value = None
        refresh_token = create_refresh_token(user.id)

        with pytest.raises(InvalidCredentialsError):
            await RefreshTokenUseCase(repo, _tokens).execute(refresh_token)
