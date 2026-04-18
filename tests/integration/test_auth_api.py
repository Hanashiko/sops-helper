import pytest
import pytest_asyncio
from uuid import uuid4

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete

from app.infrastructure.persistence.models import UserModel
from app.infrastructure.auth.password import hash_password


@pytest_asyncio.fixture
async def active_user(db_session: AsyncSession) -> UserModel:
    user = UserModel(
        id=uuid4(),
        email="api_test@example.com",
        password_hash=hash_password("ValidPassword1!"),
        full_name="API Test User",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    yield user
    await db_session.execute(delete(UserModel).where(UserModel.email == "api_test@example.com"))
    await db_session.commit()


@pytest_asyncio.fixture
async def inactive_user(db_session: AsyncSession) -> UserModel:
    user = UserModel(
        id=uuid4(),
        email="inactive_api@example.com",
        password_hash=hash_password("ValidPassword1!"),
        full_name="Inactive API User",
        is_active=False,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    yield user
    await db_session.execute(delete(UserModel).where(UserModel.email == "inactive_api@example.com"))
    await db_session.commit()


class TestLoginEndpoint:
    async def test_login_returns_200_with_tokens(
        self, api_client: AsyncClient, active_user: UserModel
    ) -> None:
        response = await api_client.post(
            "/api/v1/auth/login",
            json={"email": "api_test@example.com", "password": "ValidPassword1!"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    async def test_login_wrong_password_returns_401(
        self, api_client: AsyncClient, active_user: UserModel
    ) -> None:
        response = await api_client.post(
            "/api/v1/auth/login",
            json={"email": "api_test@example.com", "password": "WrongPassword!"},
        )
        assert response.status_code == 401
        assert response.json()["detail"] == "Invalid credentials"

    async def test_login_unknown_email_returns_401(self, api_client: AsyncClient) -> None:
        response = await api_client.post(
            "/api/v1/auth/login",
            json={"email": "ghost@example.com", "password": "any"},
        )
        assert response.status_code == 401

    async def test_login_inactive_user_returns_403(
        self, api_client: AsyncClient, inactive_user: UserModel
    ) -> None:
        response = await api_client.post(
            "/api/v1/auth/login",
            json={"email": "inactive_api@example.com", "password": "ValidPassword1!"},
        )
        assert response.status_code == 403
        assert response.json()["detail"] == "Account is disabled"

    async def test_login_invalid_email_format_returns_422(
        self, api_client: AsyncClient
    ) -> None:
        response = await api_client.post(
            "/api/v1/auth/login",
            json={"email": "not-an-email", "password": "any"},
        )
        assert response.status_code == 422


class TestRefreshEndpoint:
    async def test_refresh_returns_new_tokens(
        self, api_client: AsyncClient, active_user: UserModel
    ) -> None:
        login = await api_client.post(
            "/api/v1/auth/login",
            json={"email": "api_test@example.com", "password": "ValidPassword1!"},
        )
        refresh_token = login.json()["refresh_token"]

        response = await api_client.post(
            "/api/v1/auth/refresh", json={"refresh_token": refresh_token}
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

    async def test_refresh_with_invalid_token_returns_401(
        self, api_client: AsyncClient
    ) -> None:
        response = await api_client.post(
            "/api/v1/auth/refresh", json={"refresh_token": "not.a.token"}
        )
        assert response.status_code == 401

    async def test_refresh_with_access_token_returns_401(
        self, api_client: AsyncClient, active_user: UserModel
    ) -> None:
        login = await api_client.post(
            "/api/v1/auth/login",
            json={"email": "api_test@example.com", "password": "ValidPassword1!"},
        )
        access_token = login.json()["access_token"]

        response = await api_client.post(
            "/api/v1/auth/refresh", json={"refresh_token": access_token}
        )
        assert response.status_code == 401


class TestHealthEndpoints:
    async def test_liveness_returns_ok(self, api_client: AsyncClient) -> None:
        response = await api_client.get("/health/live")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

    async def test_readiness_returns_ok(self, api_client: AsyncClient) -> None:
        response = await api_client.get("/health/ready")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

    async def test_security_headers_present(self, api_client: AsyncClient) -> None:
        response = await api_client.get("/health/live")
        assert response.headers.get("x-frame-options") == "DENY"
        assert response.headers.get("x-content-type-options") == "nosniff"
