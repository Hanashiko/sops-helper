from collections.abc import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases.auth import LoginUseCase, RefreshTokenUseCase
from app.infrastructure.persistence.database import get_session_factory
from app.infrastructure.persistence.unit_of_work import UnitOfWork


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    factory = get_session_factory()
    async with factory() as session:
        yield session


async def get_uow(
    session: AsyncSession = Depends(get_session),
) -> AsyncGenerator[UnitOfWork, None]:
    uow = UnitOfWork(session)
    async with uow:
        yield uow


def get_login_use_case(uow: UnitOfWork = Depends(get_uow)) -> LoginUseCase:
    return LoginUseCase(uow.users)


def get_refresh_token_use_case(uow: UnitOfWork = Depends(get_uow)) -> RefreshTokenUseCase:
    return RefreshTokenUseCase(uow.users)
