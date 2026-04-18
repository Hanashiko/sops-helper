import pytest
import pytest_asyncio
from uuid import uuid4

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.persistence.models import UserModel
from app.infrastructure.persistence.user_repository import UserRepository
from app.infrastructure.persistence.unit_of_work import UnitOfWork
from app.infrastructure.auth.password import hash_password


@pytest_asyncio.fixture
async def user_in_db(db_session: AsyncSession) -> UserModel:
    model = UserModel(
        id=uuid4(),
        email="repo_test@example.com",
        password_hash=hash_password("Password123!"),
        full_name="Repo Test User",
        is_active=True,
    )
    db_session.add(model)
    await db_session.commit()
    await db_session.refresh(model)
    yield model
    # Clean up: delete the committed row so subsequent tests start clean
    await db_session.execute(delete(UserModel).where(UserModel.email == "repo_test@example.com"))
    await db_session.commit()


class TestUserRepository:
    async def test_get_by_email_returns_user(
        self, db_session: AsyncSession, user_in_db: UserModel
    ) -> None:
        repo = UserRepository(db_session)
        user = await repo.get_by_email("repo_test@example.com")
        assert user is not None
        assert user.email == "repo_test@example.com"
        assert user.full_name == "Repo Test User"

    async def test_get_by_email_returns_none_for_unknown(
        self, db_session: AsyncSession
    ) -> None:
        repo = UserRepository(db_session)
        user = await repo.get_by_email("nobody@example.com")
        assert user is None

    async def test_get_by_id_returns_user(
        self, db_session: AsyncSession, user_in_db: UserModel
    ) -> None:
        repo = UserRepository(db_session)
        user = await repo.get_by_id(user_in_db.id)
        assert user is not None
        assert user.id == user_in_db.id

    async def test_save_creates_new_user(self, db_session: AsyncSession) -> None:
        from app.domain.entities.user import User

        repo = UserRepository(db_session)
        new_user = User.create(
            email=f"new_{uuid4().hex[:8]}@example.com",
            password_hash=hash_password("pass"),
            full_name="New User",
        )
        saved = await repo.save(new_user)
        assert saved.id == new_user.id

        found = await repo.get_by_id(new_user.id)
        assert found is not None
        assert found.email == new_user.email


class TestUnitOfWork:
    async def test_commit_persists_user(self, db_session: AsyncSession) -> None:
        from app.domain.entities.user import User

        uow = UnitOfWork(db_session)
        async with uow:
            user = User.create(
                email=f"uow_{uuid4().hex[:8]}@example.com",
                password_hash=hash_password("pw"),
                full_name="UoW User",
            )
            await uow.users.save(user)
            await uow.commit()

        found = await UserRepository(db_session).get_by_id(user.id)
        assert found is not None
