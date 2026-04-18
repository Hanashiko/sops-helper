from datetime import UTC, datetime
from uuid import uuid4

from app.domain.entities.user import User
from app.domain.exceptions import (
    DomainError,
    InactiveUserError,
    InvalidCredentialsError,
    UserNotFoundError,
)


class TestUserEntity:
    def test_active_user_is_valid(self) -> None:
        user = User(
            id=uuid4(),
            email="alice@example.com",
            password_hash="hashed",
            full_name="Alice",
            is_active=True,
            created_at=datetime.now(UTC),
        )
        assert user.is_valid() is True

    def test_inactive_user_is_not_valid(self) -> None:
        user = User(
            id=uuid4(),
            email="bob@example.com",
            password_hash="hashed",
            full_name="Bob",
            is_active=False,
            created_at=datetime.now(UTC),
        )
        assert user.is_valid() is False

    def test_user_email_stored_as_provided(self) -> None:
        uid = uuid4()
        user = User(
            id=uid,
            email="test@example.com",
            password_hash="x",
            full_name="Test",
            is_active=True,
            created_at=datetime.now(UTC),
        )
        assert user.id == uid
        assert user.email == "test@example.com"


class TestExceptions:
    def test_invalid_credentials_is_domain_error(self) -> None:
        exc = InvalidCredentialsError("bad creds")
        assert isinstance(exc, DomainError)
        assert exc.message == "bad creds"

    def test_user_not_found_is_domain_error(self) -> None:
        exc = UserNotFoundError("not found")
        assert isinstance(exc, DomainError)

    def test_inactive_user_is_domain_error(self) -> None:
        exc = InactiveUserError("disabled")
        assert isinstance(exc, DomainError)
