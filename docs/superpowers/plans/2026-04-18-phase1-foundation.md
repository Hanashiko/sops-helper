# SOPS Service — Phase 1: Foundation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Збудувати working FastAPI skeleton з JWT-аутентифікацією, PostgreSQL через async SQLAlchemy, Alembic-міграціями та Docker-оточенням.

**Architecture:** Pragmatic Clean Architecture — domain/application/infrastructure/presentation шари з реального дня 1. Тільки те, що потрібно Phase 1: User entity, LoginUseCase/RefreshTokenUseCase через Repository + UnitOfWork, два auth ендпоінти + health checks.

**Tech Stack:** Python 3.12, FastAPI, uv, SQLAlchemy 2 (async) + asyncpg, Alembic, PyJWT, passlib[bcrypt], pytest-asyncio, testcontainers[postgres], httpx

---

## File Map

```
sops-service/
├── pyproject.toml                                    CREATE
├── alembic.ini                                       CREATE
├── .env.example                                      CREATE
├── .gitignore                                        CREATE
├── Dockerfile                                        CREATE
├── docker-compose.yml                                CREATE
├── docker-compose.override.yml                       CREATE
├── app/
│   ├── __init__.py                                   CREATE (empty)
│   ├── main.py                                       CREATE
│   ├── config.py                                     CREATE
│   ├── domain/
│   │   ├── __init__.py                               CREATE (empty)
│   │   ├── entities/
│   │   │   ├── __init__.py                           CREATE (empty)
│   │   │   └── user.py                               CREATE
│   │   └── exceptions.py                             CREATE
│   ├── application/
│   │   ├── __init__.py                               CREATE (empty)
│   │   ├── ports/
│   │   │   ├── __init__.py                           CREATE (empty)
│   │   │   └── user_repository.py                    CREATE
│   │   └── use_cases/
│   │       ├── __init__.py                           CREATE (empty)
│   │       └── auth.py                               CREATE
│   ├── infrastructure/
│   │   ├── __init__.py                               CREATE (empty)
│   │   ├── persistence/
│   │   │   ├── __init__.py                           CREATE (empty)
│   │   │   ├── database.py                           CREATE
│   │   │   ├── models.py                             CREATE
│   │   │   ├── unit_of_work.py                       CREATE
│   │   │   └── user_repository.py                    CREATE
│   │   └── auth/
│   │       ├── __init__.py                           CREATE (empty)
│   │       ├── jwt.py                                CREATE
│   │       └── password.py                           CREATE
│   └── presentation/
│       ├── __init__.py                               CREATE (empty)
│       ├── dependencies.py                           CREATE
│       ├── exception_handlers.py                     CREATE
│       ├── api/
│       │   ├── __init__.py                           CREATE (empty)
│       │   └── v1/
│       │       ├── __init__.py                       CREATE (empty)
│       │       └── routers/
│       │           ├── __init__.py                   CREATE (empty)
│       │           └── auth.py                       CREATE
│       └── middleware/
│           ├── __init__.py                           CREATE (empty)
│           └── security_headers.py                   CREATE
├── migrations/
│   ├── env.py                                        CREATE
│   ├── script.py.mako                                CREATE
│   └── versions/
│       └── 0001_initial_schema.py                    CREATE
└── tests/
    ├── __init__.py                                   CREATE (empty)
    ├── conftest.py                                   CREATE
    ├── unit/
    │   ├── __init__.py                               CREATE (empty)
    │   ├── test_domain.py                            CREATE
    │   ├── test_password.py                          CREATE
    │   ├── test_jwt.py                               CREATE
    │   └── test_use_cases.py                         CREATE
    └── integration/
        ├── __init__.py                               CREATE (empty)
        ├── test_repository.py                        CREATE
        └── test_auth_api.py                          CREATE
```

---

## Task 1: Project Scaffolding

**Files:**
- Create: `pyproject.toml`
- Create: `.env.example`
- Create: `.gitignore`
- Create: всі порожні `__init__.py` та директорії

- [ ] **Step 1: Ініціалізуй проєкт через uv**

```bash
cd /home/hsni/personal/web/fastapi-sops-helper
uv init --no-workspace --name sops-service --python 3.12
rm hello.py  # uv створює placeholder
```

- [ ] **Step 2: Заміни pyproject.toml**

```toml
[project]
name = "sops-service"
version = "0.1.0"
description = "SOPS-as-a-Service: centralized secrets management REST API"
requires-python = ">=3.12"
dependencies = [
    "fastapi[standard]>=0.115.0",
    "pydantic-settings>=2.7.0",
    "sqlalchemy[asyncio]>=2.0.37",
    "asyncpg>=0.30.0",
    "alembic>=1.14.0",
    "pyjwt>=2.10.0",
    "passlib[bcrypt]>=1.7.4",
    "structlog>=24.4.0",
    "prometheus-fastapi-instrumentator>=7.0.0",
    "uvicorn[standard]>=0.34.0",
    "python-multipart>=0.0.20",
    "email-validator>=2.2.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.3.0",
    "pytest-asyncio>=0.25.0",
    "httpx>=0.28.0",
    "testcontainers[postgres]>=4.9.0",
    "ruff>=0.9.0",
    "mypy>=1.14.0",
    "types-passlib>=1.7.7",
]

[tool.uv]
dev-dependencies = [
    "pytest>=8.3.0",
    "pytest-asyncio>=0.25.0",
    "httpx>=0.28.0",
    "testcontainers[postgres]>=4.9.0",
    "ruff>=0.9.0",
    "mypy>=1.14.0",
    "types-passlib>=1.7.7",
]

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]

[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "SIM"]
ignore = ["B008"]

[tool.mypy]
python_version = "3.12"
strict = true
plugins = ["pydantic.mypy"]
```

- [ ] **Step 3: Встанови залежності**

```bash
uv sync
```

Очікується: створення `.venv` та `uv.lock`, без помилок.

- [ ] **Step 4: Створи структуру директорій та порожні `__init__.py`**

```bash
mkdir -p app/domain/entities \
         app/application/ports \
         app/application/use_cases \
         app/infrastructure/persistence \
         app/infrastructure/auth \
         app/presentation/api/v1/routers \
         app/presentation/middleware \
         migrations/versions \
         tests/unit \
         tests/integration \
         docs/superpowers/plans \
         docs/superpowers/specs

touch app/__init__.py \
      app/domain/__init__.py \
      app/domain/entities/__init__.py \
      app/application/__init__.py \
      app/application/ports/__init__.py \
      app/application/use_cases/__init__.py \
      app/infrastructure/__init__.py \
      app/infrastructure/persistence/__init__.py \
      app/infrastructure/auth/__init__.py \
      app/presentation/__init__.py \
      app/presentation/api/__init__.py \
      app/presentation/api/v1/__init__.py \
      app/presentation/api/v1/routers/__init__.py \
      app/presentation/middleware/__init__.py \
      tests/__init__.py \
      tests/unit/__init__.py \
      tests/integration/__init__.py
```

- [ ] **Step 5: Створи `.env.example`**

```bash
cat > .env.example << 'EOF'
# Application
APP_ENV=development
DEBUG=false

# Database (async driver required)
DATABASE_URL=postgresql+asyncpg://sops:sops@localhost:5432/sops_db

# Redis
REDIS_URL=redis://localhost:6379/0

# JWT — generate with: openssl rand -hex 32
JWT_SECRET_KEY=change-me-in-production-use-openssl-rand-hex-32
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=15
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
EOF
```

- [ ] **Step 6: Створи `.gitignore`**

```bash
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*.pyo
.venv/
*.egg-info/
dist/
build/

# Env
.env
.env.local
.env.*.local

# uv
uv.lock

# Testing
.pytest_cache/
.coverage
htmlcov/
.mypy_cache/

# IDE
.idea/
.vscode/
*.swp

# Docker
*.log
EOF
```

- [ ] **Step 7: Commit**

```bash
git init
git add pyproject.toml .env.example .gitignore app/ tests/ migrations/ docs/
git commit -m "chore: initialize project structure with uv"
```

---

## Task 2: Config + Domain Layer

**Files:**
- Create: `app/config.py`
- Create: `app/domain/entities/user.py`
- Create: `app/domain/exceptions.py`
- Test: `tests/unit/test_domain.py`

- [ ] **Step 1: Напиши failing tests для domain**

`tests/unit/test_domain.py`:
```python
import pytest
from uuid import uuid4
from datetime import datetime, timezone

from app.domain.entities.user import User
from app.domain.exceptions import (
    DomainError,
    UserNotFoundError,
    InvalidCredentialsError,
    InactiveUserError,
)


class TestUserEntity:
    def test_active_user_is_valid(self) -> None:
        user = User(
            id=uuid4(),
            email="alice@example.com",
            password_hash="hashed",
            full_name="Alice",
            is_active=True,
            created_at=datetime.now(timezone.utc),
        )
        assert user.is_valid() is True

    def test_inactive_user_is_not_valid(self) -> None:
        user = User(
            id=uuid4(),
            email="bob@example.com",
            password_hash="hashed",
            full_name="Bob",
            is_active=False,
            created_at=datetime.now(timezone.utc),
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
            created_at=datetime.now(timezone.utc),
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
```

- [ ] **Step 2: Запусти тести — переконайся, що вони ПАДАЮТЬ**

```bash
uv run pytest tests/unit/test_domain.py -v
```

Очікується: `ImportError` або `ModuleNotFoundError`.

- [ ] **Step 3: Реалізуй `app/domain/exceptions.py`**

```python
class DomainError(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class UserNotFoundError(DomainError):
    pass


class InvalidCredentialsError(DomainError):
    pass


class InactiveUserError(DomainError):
    pass
```

- [ ] **Step 4: Реалізуй `app/domain/entities/user.py`**

```python
from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4


@dataclass
class User:
    id: UUID
    email: str
    password_hash: str
    full_name: str
    is_active: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def is_valid(self) -> bool:
        return self.is_active

    @classmethod
    def create(cls, email: str, password_hash: str, full_name: str) -> "User":
        return cls(
            id=uuid4(),
            email=email,
            password_hash=password_hash,
            full_name=full_name,
        )
```

- [ ] **Step 5: Реалізуй `app/config.py`**

```python
from functools import lru_cache
from typing import Literal

from pydantic import AnyUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    app_env: Literal["development", "staging", "production"] = "development"
    debug: bool = False

    database_url: str
    redis_url: str = "redis://localhost:6379/0"

    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 15
    jwt_refresh_token_expire_days: int = 7

    cors_origins: list[str] = ["http://localhost:3000"]

    @field_validator("database_url")
    @classmethod
    def validate_async_driver(cls, v: str) -> str:
        if not v.startswith("postgresql+asyncpg://"):
            raise ValueError("DATABASE_URL must use postgresql+asyncpg:// driver")
        return v


@lru_cache
def get_settings() -> Settings:
    return Settings()
```

- [ ] **Step 6: Запусти тести — переконайся, що вони ПРОХОДЯТЬ**

```bash
uv run pytest tests/unit/test_domain.py -v
```

Очікується: `5 passed`.

- [ ] **Step 7: Commit**

```bash
git add app/config.py app/domain/
git commit -m "feat: add domain entities, exceptions, and app config"
```

---

## Task 3: Infrastructure Auth (Password + JWT)

**Files:**
- Create: `app/infrastructure/auth/password.py`
- Create: `app/infrastructure/auth/jwt.py`
- Test: `tests/unit/test_password.py`
- Test: `tests/unit/test_jwt.py`

- [ ] **Step 1: Напиши failing tests для password**

`tests/unit/test_password.py`:
```python
import pytest
from app.infrastructure.auth.password import hash_password, verify_password


class TestPasswordHashing:
    def test_hash_is_not_plaintext(self) -> None:
        hashed = hash_password("mypassword")
        assert hashed != "mypassword"

    def test_correct_password_verifies(self) -> None:
        hashed = hash_password("correct_horse_battery_staple")
        assert verify_password("correct_horse_battery_staple", hashed) is True

    def test_wrong_password_fails(self) -> None:
        hashed = hash_password("correct")
        assert verify_password("wrong", hashed) is False

    def test_two_hashes_of_same_password_differ(self) -> None:
        h1 = hash_password("same_password")
        h2 = hash_password("same_password")
        assert h1 != h2  # bcrypt salts are unique
```

- [ ] **Step 2: Напиши failing tests для JWT**

`tests/unit/test_jwt.py`:
```python
import pytest
import time
from uuid import uuid4

import jwt as pyjwt

from app.infrastructure.auth.jwt import (
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.domain.exceptions import InvalidCredentialsError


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
        with pytest.raises(Exception):
            decode_token("invalid.token.value")
```

- [ ] **Step 3: Запусти тести — переконайся, що вони ПАДАЮТЬ**

```bash
uv run pytest tests/unit/test_password.py tests/unit/test_jwt.py -v
```

Очікується: `ImportError`.

- [ ] **Step 4: Реалізуй `app/infrastructure/auth/password.py`**

```python
from passlib.context import CryptContext

_pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12,
)


def hash_password(plain: str) -> str:
    return _pwd_context.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    return _pwd_context.verify(plain, hashed)
```

- [ ] **Step 5: Реалізуй `app/infrastructure/auth/jwt.py`**

```python
from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt

from app.config import get_settings


def create_access_token(user_id: UUID) -> str:
    settings = get_settings()
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.jwt_access_token_expire_minutes
    )
    payload = {"sub": str(user_id), "exp": expire, "type": "access"}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_refresh_token(user_id: UUID) -> str:
    settings = get_settings()
    expire = datetime.now(timezone.utc) + timedelta(
        days=settings.jwt_refresh_token_expire_days
    )
    payload = {"sub": str(user_id), "exp": expire, "type": "refresh"}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> dict[str, object]:
    settings = get_settings()
    return jwt.decode(  # type: ignore[return-value]
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )
```

- [ ] **Step 6: Додай тестовий `.env` для unit-тестів**

Щоб `get_settings()` працював у тестах без реального `.env`:

`tests/conftest.py` (буде розширений у Task 6, але зараз додай тільки env override):
```python
import os
import pytest

os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://test:test@localhost/test")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-minimum-32-chars-long-x")
```

- [ ] **Step 7: Запусти тести — переконайся, що вони ПРОХОДЯТЬ**

```bash
uv run pytest tests/unit/test_password.py tests/unit/test_jwt.py -v
```

Очікується: `8 passed`.

- [ ] **Step 8: Commit**

```bash
git add app/infrastructure/auth/ tests/unit/test_password.py tests/unit/test_jwt.py tests/conftest.py
git commit -m "feat: add password hashing and JWT token utilities"
```

---

## Task 4: Application Layer (Ports + Use Cases)

**Files:**
- Create: `app/application/ports/user_repository.py`
- Create: `app/application/use_cases/auth.py`
- Test: `tests/unit/test_use_cases.py`

- [ ] **Step 1: Напиши failing tests для use cases (unit, з mock-репозиторієм)**

`tests/unit/test_use_cases.py`:
```python
import pytest
from uuid import uuid4
from unittest.mock import AsyncMock, MagicMock

from app.application.use_cases.auth import LoginUseCase, RefreshTokenUseCase, TokenPair
from app.domain.entities.user import User
from app.domain.exceptions import InvalidCredentialsError, InactiveUserError
from app.infrastructure.auth.password import hash_password
from app.infrastructure.auth.jwt import create_refresh_token, create_access_token


def make_user(is_active: bool = True) -> User:
    return User(
        id=uuid4(),
        email="test@example.com",
        password_hash=hash_password("CorrectPassword1!"),
        full_name="Test User",
        is_active=is_active,
    )


class TestLoginUseCase:
    async def test_returns_token_pair_on_success(self) -> None:
        user = make_user()
        repo = AsyncMock()
        repo.get_by_email.return_value = user

        result = await LoginUseCase(repo).execute("test@example.com", "CorrectPassword1!")

        assert isinstance(result, TokenPair)
        assert result.token_type == "bearer"
        assert result.access_token
        assert result.refresh_token

    async def test_raises_on_wrong_password(self) -> None:
        user = make_user()
        repo = AsyncMock()
        repo.get_by_email.return_value = user

        with pytest.raises(InvalidCredentialsError):
            await LoginUseCase(repo).execute("test@example.com", "WrongPassword!")

    async def test_raises_on_unknown_email(self) -> None:
        repo = AsyncMock()
        repo.get_by_email.return_value = None

        with pytest.raises(InvalidCredentialsError):
            await LoginUseCase(repo).execute("nobody@example.com", "any")

    async def test_raises_on_inactive_user(self) -> None:
        user = make_user(is_active=False)
        repo = AsyncMock()
        repo.get_by_email.return_value = user

        with pytest.raises(InactiveUserError):
            await LoginUseCase(repo).execute("test@example.com", "CorrectPassword1!")


class TestRefreshTokenUseCase:
    async def test_returns_new_token_pair(self) -> None:
        user = make_user()
        repo = AsyncMock()
        repo.get_by_id.return_value = user
        refresh_token = create_refresh_token(user.id)

        result = await RefreshTokenUseCase(repo).execute(refresh_token)

        assert isinstance(result, TokenPair)
        assert result.access_token

    async def test_raises_on_invalid_token(self) -> None:
        repo = AsyncMock()

        with pytest.raises(InvalidCredentialsError):
            await RefreshTokenUseCase(repo).execute("garbage.token.value")

    async def test_raises_when_using_access_token(self) -> None:
        user = make_user()
        repo = AsyncMock()
        repo.get_by_id.return_value = user
        access_token = create_access_token(user.id)

        with pytest.raises(InvalidCredentialsError):
            await RefreshTokenUseCase(repo).execute(access_token)

    async def test_raises_when_user_not_found(self) -> None:
        user = make_user()
        repo = AsyncMock()
        repo.get_by_id.return_value = None
        refresh_token = create_refresh_token(user.id)

        with pytest.raises(InvalidCredentialsError):
            await RefreshTokenUseCase(repo).execute(refresh_token)
```

- [ ] **Step 2: Запусти тести — переконайся, що вони ПАДАЮТЬ**

```bash
uv run pytest tests/unit/test_use_cases.py -v
```

Очікується: `ImportError`.

- [ ] **Step 3: Реалізуй `app/application/ports/user_repository.py`**

```python
from typing import Protocol
from uuid import UUID

from app.domain.entities.user import User


class AbstractUserRepository(Protocol):
    async def get_by_id(self, user_id: UUID) -> User | None: ...
    async def get_by_email(self, email: str) -> User | None: ...
    async def save(self, user: User) -> User: ...
```

- [ ] **Step 4: Реалізуй `app/application/use_cases/auth.py`**

```python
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
```

- [ ] **Step 5: Запусти тести — переконайся, що вони ПРОХОДЯТЬ**

```bash
uv run pytest tests/unit/test_use_cases.py -v
```

Очікується: `8 passed`.

- [ ] **Step 6: Запусти всі unit-тести**

```bash
uv run pytest tests/unit/ -v
```

Очікується: `21 passed`.

- [ ] **Step 7: Commit**

```bash
git add app/application/ tests/unit/test_use_cases.py
git commit -m "feat: add user repository port and auth use cases"
```

---

## Task 5: ORM Models + Database Connection

**Files:**
- Create: `app/infrastructure/persistence/models.py`
- Create: `app/infrastructure/persistence/database.py`

Ці файли не тестуються окремо — вони будуть протестовані в Task 6 через testcontainers.

- [ ] **Step 1: Реалізуй `app/infrastructure/persistence/models.py`**

```python
import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        PgUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    roles: Mapped[list["RoleModel"]] = relationship(
        secondary="user_roles", back_populates="users", lazy="selectin"
    )


class RoleModel(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    users: Mapped[list["UserModel"]] = relationship(
        secondary="user_roles", back_populates="roles", lazy="selectin"
    )


class UserRoleModel(Base):
    __tablename__ = "user_roles"

    user_id: Mapped[uuid.UUID] = mapped_column(
        PgUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    role_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True
    )
```

- [ ] **Step 2: Реалізуй `app/infrastructure/persistence/database.py`**

```python
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import get_settings

_engine: AsyncEngine | None = None
_session_factory: async_sessionmaker[AsyncSession] | None = None


def get_engine() -> AsyncEngine:
    global _engine
    if _engine is None:
        settings = get_settings()
        _engine = create_async_engine(
            settings.database_url,
            echo=settings.debug,
            pool_size=10,
            max_overflow=20,
        )
    return _engine


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    global _session_factory
    if _session_factory is None:
        _session_factory = async_sessionmaker(
            get_engine(),
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )
    return _session_factory


def override_session_factory(factory: async_sessionmaker[AsyncSession]) -> None:
    """Used in tests to inject a test session factory."""
    global _session_factory
    _session_factory = factory


def reset_session_factory() -> None:
    """Used in tests to restore the original session factory."""
    global _session_factory
    _session_factory = None
```

- [ ] **Step 3: Commit**

```bash
git add app/infrastructure/persistence/models.py app/infrastructure/persistence/database.py
git commit -m "feat: add SQLAlchemy ORM models and async database connection"
```

---

## Task 6: UserRepository + UnitOfWork + Integration Tests

**Files:**
- Create: `app/infrastructure/persistence/user_repository.py`
- Create: `app/infrastructure/persistence/unit_of_work.py`
- Modify: `tests/conftest.py` (додати testcontainers fixtures)
- Test: `tests/integration/test_repository.py`

- [ ] **Step 1: Напиши failing integration tests для репозиторію**

`tests/integration/test_repository.py`:
```python
import pytest
import pytest_asyncio
from uuid import uuid4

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
    return model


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
```

- [ ] **Step 2: Розшир `tests/conftest.py` — додай testcontainers fixtures**

```python
import os
import pytest
import pytest_asyncio
from collections.abc import AsyncGenerator, Generator

os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://test:test@localhost/test")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-minimum-32-chars-long-x")

from testcontainers.postgres import PostgresContainer  # noqa: E402
from sqlalchemy.ext.asyncio import (  # noqa: E402
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from httpx import AsyncClient, ASGITransport  # noqa: E402

from app.infrastructure.persistence.models import Base  # noqa: E402
from app.infrastructure.persistence import database as db_module  # noqa: E402
from app.presentation.dependencies import get_session  # noqa: E402


@pytest.fixture(scope="session")
def postgres_container() -> Generator[PostgresContainer, None, None]:
    with PostgresContainer("postgres:16-alpine") as pg:
        yield pg


@pytest_asyncio.fixture(scope="session")
async def db_engine(postgres_container: PostgresContainer) -> AsyncGenerator[AsyncEngine, None]:
    raw_url = postgres_container.get_connection_url()
    # Convert sync psycopg2 URL to async asyncpg URL
    async_url = raw_url.replace("postgresql+psycopg2://", "postgresql+asyncpg://").replace(
        "postgresql://", "postgresql+asyncpg://"
    )
    engine = create_async_engine(async_url, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(db_engine: AsyncEngine) -> AsyncGenerator[AsyncSession, None]:
    factory = async_sessionmaker(
        db_engine, class_=AsyncSession, expire_on_commit=False, autoflush=False
    )
    async with factory() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def api_client(db_engine: AsyncEngine) -> AsyncGenerator[AsyncClient, None]:
    test_factory = async_sessionmaker(
        db_engine, class_=AsyncSession, expire_on_commit=False, autoflush=False
    )

    async def override_get_session() -> AsyncGenerator[AsyncSession, None]:
        async with test_factory() as session:
            yield session

    from app.main import create_app

    app = create_app()
    app.dependency_overrides[get_session] = override_get_session

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client
```

- [ ] **Step 3: Запусти тести — переконайся, що вони ПАДАЮТЬ**

```bash
uv run pytest tests/integration/test_repository.py -v
```

Очікується: `ImportError` — модулі ще не реалізовані.

- [ ] **Step 4: Реалізуй `app/infrastructure/persistence/user_repository.py`**

```python
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.user import User
from app.infrastructure.persistence.models import UserModel


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, user_id: UUID) -> User | None:
        result = await self._session.execute(
            select(UserModel).where(UserModel.id == user_id)
        )
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def get_by_email(self, email: str) -> User | None:
        result = await self._session.execute(
            select(UserModel).where(UserModel.email == email)
        )
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def save(self, user: User) -> User:
        model = UserModel(
            id=user.id,
            email=user.email,
            password_hash=user.password_hash,
            full_name=user.full_name,
            is_active=user.is_active,
            created_at=user.created_at,
        )
        self._session.add(model)
        await self._session.flush()
        return user

    def _to_entity(self, model: UserModel) -> User:
        return User(
            id=model.id,
            email=model.email,
            password_hash=model.password_hash,
            full_name=model.full_name,
            is_active=model.is_active,
            created_at=model.created_at,
        )
```

- [ ] **Step 5: Реалізуй `app/infrastructure/persistence/unit_of_work.py`**

```python
from types import TracebackType

from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.persistence.user_repository import UserRepository


class UnitOfWork:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self.users = UserRepository(session)

    async def commit(self) -> None:
        await self._session.commit()

    async def rollback(self) -> None:
        await self._session.rollback()

    async def __aenter__(self) -> "UnitOfWork":
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if exc_type:
            await self.rollback()
```

- [ ] **Step 6: Запусти integration тести**

```bash
uv run pytest tests/integration/test_repository.py -v
```

Очікується: `5 passed` (Docker має бути запущений для testcontainers).

- [ ] **Step 7: Commit**

```bash
git add app/infrastructure/persistence/user_repository.py \
        app/infrastructure/persistence/unit_of_work.py \
        tests/conftest.py \
        tests/integration/test_repository.py
git commit -m "feat: add UserRepository, UnitOfWork, and testcontainers integration tests"
```

---

## Task 7: Presentation Layer

**Files:**
- Create: `app/presentation/exception_handlers.py`
- Create: `app/presentation/middleware/security_headers.py`
- Create: `app/presentation/dependencies.py`
- Create: `app/presentation/api/v1/routers/auth.py`
- Create: `app/main.py`
- Test: `tests/integration/test_auth_api.py`

- [ ] **Step 1: Напиши failing integration tests для API**

`tests/integration/test_auth_api.py`:
```python
import pytest
import pytest_asyncio
from uuid import uuid4

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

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
    return user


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
    return user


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
```

- [ ] **Step 2: Запусти тести — переконайся, що вони ПАДАЮТЬ**

```bash
uv run pytest tests/integration/test_auth_api.py -v
```

Очікується: `ImportError` — `app.main` ще не існує.

- [ ] **Step 3: Реалізуй `app/presentation/exception_handlers.py`**

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.domain.exceptions import DomainError, InactiveUserError, InvalidCredentialsError


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(InvalidCredentialsError)
    async def invalid_credentials_handler(
        request: Request, exc: InvalidCredentialsError
    ) -> JSONResponse:
        return JSONResponse(status_code=401, content={"detail": "Invalid credentials"})

    @app.exception_handler(InactiveUserError)
    async def inactive_user_handler(
        request: Request, exc: InactiveUserError
    ) -> JSONResponse:
        return JSONResponse(status_code=403, content={"detail": "Account is disabled"})

    @app.exception_handler(DomainError)
    async def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": exc.message})
```

- [ ] **Step 4: Реалізуй `app/presentation/middleware/security_headers.py`**

```python
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: object) -> Response:
        response: Response = await call_next(request)  # type: ignore[operator]
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Strict-Transport-Security"] = (
            "max-age=31536000; includeSubDomains"
        )
        return response
```

- [ ] **Step 5: Реалізуй `app/presentation/dependencies.py`**

```python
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


async def get_uow(session: AsyncSession = Depends(get_session)) -> AsyncGenerator[UnitOfWork, None]:
    uow = UnitOfWork(session)
    async with uow:
        yield uow


def get_login_use_case(uow: UnitOfWork = Depends(get_uow)) -> LoginUseCase:
    return LoginUseCase(uow.users)


def get_refresh_token_use_case(uow: UnitOfWork = Depends(get_uow)) -> RefreshTokenUseCase:
    return RefreshTokenUseCase(uow.users)
```

- [ ] **Step 6: Реалізуй `app/presentation/api/v1/routers/auth.py`**

```python
from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr

from app.application.use_cases.auth import LoginUseCase, RefreshTokenUseCase
from app.presentation.dependencies import get_login_use_case, get_refresh_token_use_case

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str


@router.post("/login", response_model=TokenResponse)
async def login(
    body: LoginRequest,
    use_case: LoginUseCase = Depends(get_login_use_case),
) -> TokenResponse:
    tokens = await use_case.execute(body.email, body.password)
    return TokenResponse(
        access_token=tokens.access_token,
        refresh_token=tokens.refresh_token,
        token_type=tokens.token_type,
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    body: RefreshRequest,
    use_case: RefreshTokenUseCase = Depends(get_refresh_token_use_case),
) -> TokenResponse:
    tokens = await use_case.execute(body.refresh_token)
    return TokenResponse(
        access_token=tokens.access_token,
        refresh_token=tokens.refresh_token,
        token_type=tokens.token_type,
    )
```

- [ ] **Step 7: Реалізуй `app/main.py`**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.presentation.api.v1.routers.auth import router as auth_router
from app.presentation.exception_handlers import register_exception_handlers
from app.presentation.middleware.security_headers import SecurityHeadersMiddleware


def create_app() -> FastAPI:
    settings = get_settings()

    application = FastAPI(
        title="SOPS Secrets Manager",
        description="Centralized SOPS-encrypted secrets management REST API",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    application.add_middleware(SecurityHeadersMiddleware)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(application)
    application.include_router(auth_router, prefix="/api/v1")

    @application.get("/health/live", tags=["health"])
    async def liveness() -> dict[str, str]:
        return {"status": "ok"}

    @application.get("/health/ready", tags=["health"])
    async def readiness() -> dict[str, str]:
        return {"status": "ok"}

    return application


app = create_app()
```

- [ ] **Step 8: Запусти всі integration тести**

```bash
uv run pytest tests/integration/ -v
```

Очікується: `18 passed`.

- [ ] **Step 9: Запусти повний набір тестів**

```bash
uv run pytest -v
```

Очікується: `39 passed`.

- [ ] **Step 10: Commit**

```bash
git add app/presentation/ app/main.py tests/integration/test_auth_api.py
git commit -m "feat: add presentation layer — auth routers, middleware, exception handlers"
```

---

## Task 8: Alembic Migrations + Seed

**Files:**
- Create: `alembic.ini`
- Modify: `migrations/env.py`
- Create: `migrations/script.py.mako`
- Create: `migrations/versions/0001_initial_schema.py`

- [ ] **Step 1: Ініціалізуй Alembic**

```bash
uv run alembic init migrations
```

Очікується: створення `alembic.ini` та `migrations/` з `env.py`, `script.py.mako`.

- [ ] **Step 2: Заміни `alembic.ini`**

Знайди рядок `sqlalchemy.url = ...` і залиш його як placeholder — env.py буде перезаписувати:

```ini
[alembic]
script_location = migrations
prepend_sys_path = .
version_path_separator = os
sqlalchemy.url = postgresql+asyncpg://placeholder/placeholder

[post_write_hooks]

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console
qualname =

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
datefmt = %H:%M:%S
```

- [ ] **Step 3: Заміни `migrations/env.py`**

```python
import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

from app.config import get_settings
from app.infrastructure.persistence.models import Base

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def get_url() -> str:
    return get_settings().database_url


def run_migrations_offline() -> None:
    context.configure(
        url=get_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: object) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)  # type: ignore[arg-type]
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    configuration = config.get_section(config.config_ini_section, {})
    configuration["sqlalchemy.url"] = get_url()
    connectable = async_engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
```

- [ ] **Step 4: Створи першу міграцію вручну**

Створи файл `migrations/versions/0001_initial_schema.py`:

```python
"""Initial schema: users, roles, user_roles + seed data

Revision ID: 0001
Revises:
Create Date: 2026-04-18
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    # roles
    op.create_table(
        "roles",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    # users
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    # user_roles
    op.create_table(
        "user_roles",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("role_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["role_id"], ["roles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "role_id"),
    )

    # Seed: базові ролі
    op.execute("""
        INSERT INTO roles (name, description) VALUES
        ('admin', 'Full system access'),
        ('editor', 'Can read and write secrets'),
        ('viewer', 'Read-only access to secrets')
    """)

    # Seed: тестовий адмін (password: Admin1234!)
    # bcrypt hash of "Admin1234!" with cost=12
    op.execute("""
        INSERT INTO users (id, email, password_hash, full_name, is_active)
        VALUES (
            gen_random_uuid(),
            'admin@sops.local',
            '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBXPJZaZpO8J2.',
            'System Administrator',
            true
        )
    """)

    # Assign admin role to admin user
    op.execute("""
        INSERT INTO user_roles (user_id, role_id)
        SELECT u.id, r.id
        FROM users u, roles r
        WHERE u.email = 'admin@sops.local' AND r.name = 'admin'
    """)


def downgrade() -> None:
    op.drop_table("user_roles")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
    op.drop_table("roles")
```

**ВАЖЛИВО**: bcrypt-хеш у seed даних — це захардкоджений хеш для тестового адміна. У реальному prod потрібно змінити через API. Пароль: `Admin1234!`

Щоб згенерувати власний хеш:
```bash
uv run python -c "from app.infrastructure.auth.password import hash_password; print(hash_password('Admin1234!'))"
```
Заміни значення у міграції на отриманий хеш.

- [ ] **Step 5: Перевір міграцію локально (потрібен PostgreSQL)**

Якщо PostgreSQL запущений через docker-compose:
```bash
docker compose up postgres -d
# Почекай healthcheck
DATABASE_URL=postgresql+asyncpg://sops:sops@localhost:5432/sops_db uv run alembic upgrade head
```

Очікується: міграція застосована без помилок.

- [ ] **Step 6: Перевір таблиці**

```bash
docker compose exec postgres psql -U sops -d sops_db -c "\dt"
```

Очікується: `roles`, `users`, `user_roles`.

- [ ] **Step 7: Commit**

```bash
git add alembic.ini migrations/
git commit -m "feat: add Alembic migrations with initial schema and seed data"
```

---

## Task 9: Dockerfile + docker-compose

**Files:**
- Create: `Dockerfile`
- Create: `docker-compose.yml`
- Create: `docker-compose.override.yml`

- [ ] **Step 1: Створи `Dockerfile`**

```dockerfile
# ── Stage 1: Builder ──────────────────────────────────────────────────────────
FROM python:3.12-slim AS builder

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc libpq-dev curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install uv
COPY --from=ghcr.io/astral-sh/uv:0.5.24 /uv /usr/local/bin/uv

# Download pinned SOPS binary (used in Phase 5, but installed here for later)
ARG SOPS_VERSION=v3.9.4
RUN curl -fsSL \
    "https://github.com/getsops/sops/releases/download/${SOPS_VERSION}/sops-${SOPS_VERSION}.linux.amd64" \
    -o /usr/local/bin/sops && chmod +x /usr/local/bin/sops

WORKDIR /build

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-cache

# ── Stage 2: Runtime ──────────────────────────────────────────────────────────
FROM python:3.12-slim AS runtime

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 ca-certificates git curl \
    && rm -rf /var/lib/apt/lists/*

# Copy SOPS binary from builder
COPY --from=builder /usr/local/bin/sops /usr/local/bin/sops

# Copy venv from builder
COPY --from=builder /build/.venv /app/.venv

# Create non-root user
RUN groupadd -g 1001 appuser && \
    useradd -u 1001 -g appuser -s /bin/sh -m appuser

WORKDIR /app

COPY --chown=appuser:appuser . .

USER appuser

ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONPATH=/app

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8000/health/live || exit 1

ENTRYPOINT ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
```

- [ ] **Step 2: Створи `docker-compose.yml`**

```yaml
services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: sops
      POSTGRES_PASSWORD: sops
      POSTGRES_DB: sops_db
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U sops -d sops_db"]
      interval: 5s
      timeout: 5s
      retries: 10
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 5
    ports:
      - "6379:6379"

  localstack:
    image: localstack/localstack:3.8
    environment:
      SERVICES: kms
      DEFAULT_REGION: us-east-1
      LOCALSTACK_AUTH_TOKEN: ""
    ports:
      - "4566:4566"
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:4566/_localstack/health"]
      interval: 10s
      timeout: 5s
      retries: 10

  api:
    build:
      context: .
      target: runtime
    env_file: .env
    ports:
      - "8000:8000"
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health/live"]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  postgres_data:
  redis_data:
```

- [ ] **Step 3: Створи `docker-compose.override.yml`**

```yaml
# Dev overrides: hot reload, source code mount
services:
  api:
    command: >
      uvicorn app.main:app
      --host 0.0.0.0
      --port 8000
      --reload
      --reload-dir /app/app
    volumes:
      - ./app:/app/app:ro
    environment:
      DEBUG: "true"
```

- [ ] **Step 4: Створи `.env` для локального запуску**

```bash
cp .env.example .env
# Відредагуй .env — значення вже правильні для docker-compose
```

Вміст `.env`:
```
APP_ENV=development
DEBUG=false
DATABASE_URL=postgresql+asyncpg://sops:sops@postgres:5432/sops_db
REDIS_URL=redis://redis:6379/0
JWT_SECRET_KEY=dev-secret-key-change-in-production-openssl-rand-hex-32
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=15
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

- [ ] **Step 5: Збудуй і перевір образ**

```bash
docker compose build api
```

Очікується: успішний build, обидва stages.

- [ ] **Step 6: Запусти всі сервіси**

```bash
docker compose up -d
```

Очікується: всі 4 сервіси healthy.

- [ ] **Step 7: Застосуй міграції всередині stack**

```bash
docker compose exec api alembic upgrade head
```

Очікується: `Running upgrade  -> 0001`.

- [ ] **Step 8: Перевір health endpoints**

```bash
curl http://localhost:8000/health/live
# {"status":"ok"}

curl http://localhost:8000/health/ready
# {"status":"ok"}
```

- [ ] **Step 9: Перевір розмір образу**

```bash
docker images sops-service --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}"
```

Очікується: < 300MB.

- [ ] **Step 10: Commit**

```bash
git add Dockerfile docker-compose.yml docker-compose.override.yml
git commit -m "feat: add multi-stage Dockerfile and docker-compose with all services"
```

---

## Task 10: Final Verification

- [ ] **Step 1: Запусти повний набір тестів**

```bash
uv run pytest -v --tb=short
```

Очікується: всі тести проходять, жодних помилок.

- [ ] **Step 2: Перевір покриття**

```bash
uv run pytest --cov=app --cov-report=term-missing
```

Очікується: ≥ 70% для бізнес-логіки (`app/domain/`, `app/application/`, `app/infrastructure/auth/`).

- [ ] **Step 3: Запусти linter**

```bash
uv run ruff check app/ tests/
```

Очікується: `All checks passed.`

- [ ] **Step 4: Перевір `/docs`**

```bash
curl http://localhost:8000/docs
```

Або відкрий у браузері: `http://localhost:8000/docs`

Очікується: Swagger UI з ендпоінтами `/api/v1/auth/login`, `/api/v1/auth/refresh`, `/health/live`, `/health/ready`.

- [ ] **Step 5: Тест повного циклу через curl**

```bash
# Login
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@sops.local","password":"Admin1234!"}' \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['access_token'])")

echo "Access token: ${TOKEN:0:20}..."

# Refresh
curl -s -X POST http://localhost:8000/api/v1/auth/refresh \
  -H "Content-Type: application/json" \
  -d "{\"refresh_token\":\"$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
    -H 'Content-Type: application/json' \
    -d '{\"email\":\"admin@sops.local\",\"password\":\"Admin1234!\"}' \
    | python3 -c 'import sys,json; print(json.load(sys.stdin)[\"refresh_token\"])')\"}" \
  | python3 -m json.tool
```

- [ ] **Step 6: Final commit**

```bash
git add .
git commit -m "chore: Phase 1 complete — foundation with auth, DB, Docker"
```

---

## Self-Review Checklist

**Spec coverage (Phase 1):**
- ✅ `pyproject.toml` з uv
- ✅ FastAPI app factory
- ✅ `/health/live`, `/health/ready`
- ✅ PostgreSQL async connection (asyncpg)
- ✅ Alembic міграція (users, roles, user_roles) + seed
- ✅ JWT auth (login/refresh endpoints)
- ✅ Domain entities + exceptions
- ✅ Repository Pattern (AbstractUserRepository + UserRepository)
- ✅ Unit of Work
- ✅ Dependency Injection через FastAPI Depends()
- ✅ Security headers middleware
- ✅ Centralized exception handler
- ✅ testcontainers integration tests
- ✅ multi-stage Dockerfile (non-root, < 300MB)
- ✅ docker-compose (postgres + redis + localstack + api)
- ✅ docker-compose.override.yml (hot reload)
- ✅ `.env.example`

**Not in Phase 1 (intentionally):**
- RBAC/Casbin → Phase 3
- Rate limiting на /auth/login → Phase 5+
- Redis token blacklist → Phase 2/3
- structlog → Phase 6
- prometheus → Phase 6
- starlette-admin → Phase 7
- `/health/ready` DB check → Phase 6
