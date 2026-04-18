from dataclasses import dataclass
from uuid import UUID

from app.application.ports.user_repository import AbstractUserRepository
from app.domain.exceptions import InactiveUserError, InvalidCredentialsError
from app.infrastructure.auth.jwt import create_access_token, create_refresh_token, decode_token
from app.infrastructure.auth.password import verify_password


@dataclass
class TokenPair:
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class LoginUseCase:
    def __init__(self, user_repository: AbstractUserRepository) -> None:
        self._users = user_repository

    async def execute(self, email: str, password: str) -> TokenPair:
        user = await self._users.get_by_email(email)
        if not user or not verify_password(password, user.password_hash):
            raise InvalidCredentialsError("Invalid email or password")
        if not user.is_active:
            raise InactiveUserError("User account is disabled")
        return TokenPair(
            access_token=create_access_token(user.id),
            refresh_token=create_refresh_token(user.id),
        )


class RefreshTokenUseCase:
    def __init__(self, user_repository: AbstractUserRepository) -> None:
        self._users = user_repository

    async def execute(self, refresh_token: str) -> TokenPair:
        try:
            payload = decode_token(refresh_token)
        except Exception as exc:
            raise InvalidCredentialsError("Invalid or expired token") from exc

        if payload.get("type") != "refresh":
            raise InvalidCredentialsError("Token is not a refresh token")

        user_id = UUID(str(payload["sub"]))
        user = await self._users.get_by_id(user_id)
        if not user or not user.is_active:
            raise InvalidCredentialsError("User not found or inactive")

        return TokenPair(
            access_token=create_access_token(user.id),
            refresh_token=create_refresh_token(user.id),
        )
