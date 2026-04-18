# SOPS-as-a-Service: Phase 1 Design

**Date:** 2026-04-18
**Scope:** Phase 1 — Foundation (auth, health, DB setup, Docker)
**Full spec:** `PROJECT.md`

## Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Dependency manager | `uv` | Faster CI/Docker builds |
| Architecture | Pragmatic Clean Architecture | Real layers from day 1, no stubs |
| DB in tests | testcontainers (real Postgres) | Catches Postgres-specific issues early |
| Existing code | Build from scratch | Don't inherit fastapi-admin-test patterns |

## Phase 1 Scope

### What gets built
- `pyproject.toml` with all Phase 1 deps (FastAPI, SQLAlchemy async, asyncpg, Alembic, pyjwt, passlib, structlog, prometheus-fastapi-instrumentator)
- `app/config.py` — Pydantic BaseSettings from env
- `app/main.py` — FastAPI factory, `/health/live`, `/health/ready`, security headers middleware
- Domain: `User` entity, `DomainError` base exception
- Application: `AbstractUserRepository` (Protocol), `LoginUseCase`, `RefreshTokenUseCase`
- Infrastructure: async SQLAlchemy engine + session, ORM models (users, roles, user_roles), `UnitOfWork`, `UserRepository`, JWT encode/decode, bcrypt password hashing
- Presentation: `/api/v1/auth/login`, `/api/v1/auth/refresh`, centralized exception handler, security headers middleware
- Alembic migration: `users`, `roles`, `user_roles` tables + seed (Admin/Editor/Viewer roles + test admin user)
- Dockerfile (multi-stage builder+runtime, non-root uid=1001)
- `docker-compose.yml` (api + postgres:16-alpine + redis:7-alpine + localstack)
- `docker-compose.override.yml` (hot reload, bind mounts)
- Tests: `testcontainers` integration tests for login/refresh/invalid creds

### What does NOT get built in Phase 1
- RBAC/Casbin (Phase 3)
- Git/GitHub integration (Phase 4)
- SOPS/KMS (Phase 5)
- Audit log (Phase 6)
- Admin panel / Jinja pages (Phase 7)

## File Structure

```
sops-service/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── domain/
│   │   ├── entities/user.py
│   │   └── exceptions.py
│   ├── application/
│   │   ├── ports/user_repository.py
│   │   └── use_cases/auth.py
│   ├── infrastructure/
│   │   ├── persistence/
│   │   │   ├── database.py
│   │   │   ├── models.py
│   │   │   ├── unit_of_work.py
│   │   │   └── user_repository.py
│   │   └── auth/
│   │       ├── jwt.py
│   │       └── password.py
│   └── presentation/
│       ├── api/v1/routers/auth.py
│       ├── dependencies.py
│       ├── middleware/security_headers.py
│       └── exception_handlers.py
├── migrations/
├── tests/
│   ├── integration/test_auth.py
│   └── conftest.py
├── Dockerfile
├── docker-compose.yml
├── docker-compose.override.yml
├── pyproject.toml
├── alembic.ini
└── .env.example
```

## Security Notes
- JWT: access TTL=15min, refresh TTL=7days, HS256 with SECRET_KEY from env
- Passwords: bcrypt cost=12
- Security headers: HSTS, X-Frame-Options: DENY, X-Content-Type-Options: nosniff, CSP
- No hardcoded credentials anywhere — all from env/BaseSettings
