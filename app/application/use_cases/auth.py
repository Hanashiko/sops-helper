from dataclasses import dataclass
from uuid import UUID

from app.application.ports.password_hasher import AbstractPasswordHasher
from app.application.ports.token_service import AbstractTokenService
from app.application.ports.user_repository import AbstractUserRepository
from app.domain.exceptions import InactiveUserError, InvalidCredentialsError


@dataclass
class TokenPair:
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class LoginUseCase:
    def __init__(
        self,
        user_repository: AbstractUserRepository,
        password_hasher: AbstractPasswordHasher,
        token_service: AbstractTokenService,
    ) -> None:
        self._users = user_repository
        self._password_hasher = password_hasher
        self._token_service = token_service

    async def execute(self, email: str, password: str) -> TokenPair:
        user = await self._users.get_by_email(email)
        if not user or not self._password_hasher.verify(password, user.password_hash):
            raise InvalidCredentialsError("Invalid email or password")
        if not user.is_active:
            raise InactiveUserError("User account is disabled")
        return TokenPair(
            access_token=self._token_service.create_access_token(user.id),
            refresh_token=self._token_service.create_refresh_token(user.id),
        )


class RefreshTokenUseCase:
    def __init__(
        self,
        user_repository: AbstractUserRepository,
        token_service: AbstractTokenService,
    ) -> None:
        self._users = user_repository
        self._token_service = token_service

    async def execute(self, refresh_token: str) -> TokenPair:
        try:
            payload = self._token_service.decode_token(refresh_token)
        except Exception as exc:
            raise InvalidCredentialsError("Invalid or expired token") from exc

        if payload.get("type") != "refresh":
            raise InvalidCredentialsError("Token is not a refresh token")

        user_id = UUID(str(payload["sub"]))
        user = await self._users.get_by_id(user_id)
        if not user or not user.is_active:
            raise InvalidCredentialsError("User not found or inactive")

        return TokenPair(
            access_token=self._token_service.create_access_token(user.id),
            refresh_token=self._token_service.create_refresh_token(user.id),
        )
