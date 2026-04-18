from uuid import UUID

from app.infrastructure.auth.jwt import (
    create_access_token,
    create_refresh_token,
    decode_token,
)


class JwtTokenService:
    def create_access_token(self, user_id: UUID) -> str:
        return create_access_token(user_id)

    def create_refresh_token(self, user_id: UUID) -> str:
        return create_refresh_token(user_id)

    def decode_token(self, token: str) -> dict[str, object]:
        return decode_token(token)
