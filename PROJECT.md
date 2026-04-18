# SOPS-as-a-Service: Secrets Management REST API

## Контекст і ціль проєкту

Побудувати production-grade REST API для централізованого керування SOPS-зашифрованими секретами у Git-репозиторіях з інтеграцією AWS KMS. Це курсовий проєкт, який має демонструвати володіння архітектурними патернами, ООП, асинхронним програмуванням, роботою з Kubernetes-екосистемою.

Основна ідея: замість того, щоб DevOps-інженери редагували SOPS-файли локально через CLI, система надає REST API, який декриптує секрети, дозволяє редагувати, валідує, енкриптує назад і створює pull request у Git-репозиторії. Всі дії логуються в audit log, доступи контролюються через RBAC.

## Технологічний стек (строго дотримуватись)

**Backend:**
- Python 3.12+
- FastAPI (latest stable)
- Pydantic v2 для валідації
- SQLAlchemy 2.0+ (async) + asyncpg драйвер
- Alembic для міграцій
- PostgreSQL 16 як основна БД
- Redis 7 для кешу, distributed locks, rate limiting

**Інтеграції:**
- `boto3` для AWS KMS
- SOPS: викликати бінарник `sops` через `asyncio.subprocess` (НЕ реалізовувати шифрування з нуля, НЕ використовувати CGO-bindings)
- `PyGithub` або `httpx` для GitHub API (clone/commit/PR)
- `ruamel.yaml` для парсингу YAML зі збереженням коментарів і порядку ключів
- `GitPython` або прямі subprocess-виклики git

**Auth & Security:**
- JWT через `python-jose` або `pyjwt`
- `passlib` з bcrypt для хешування паролів
- `pycasbin` для RBAC

**UI:**
- FastAPI Swagger UI (`/docs`) — нічого не допилювати, використати as-is
- `starlette-admin` для адмін-панелі (керування користувачами, ролями, репозиторіями, перегляд audit log)
- Мінімум 2-3 Jinja2-сторінки для редагування секретів з textarea (тільки там, де Swagger незручний)

**Observability:**
- `structlog` для structured logging (JSON output)
- `prometheus-client` або `prometheus-fastapi-instrumentator` для метрик
- Health checks: `/health/live`, `/health/ready`

**Testing:**
- pytest, pytest-asyncio
- `httpx.AsyncClient` для API-тестів
- `testcontainers` для PostgreSQL і LocalStack (емуляція KMS)
- Покриття мінімум 70% на бізнес-логіку

**Dependency management:**
- `uv` або `poetry` (обери одне, дотримуйся послідовно)

**Containerization:**
- Multi-stage Dockerfile (builder + runtime stages)
- docker-compose.yml для локального dev-оточення з усіма залежностями
- Образи мають бути distroless або на базі python:3.12-slim, non-root user

## Архітектура: шари і патерни

Проєкт має бути структурований за принципами **Clean Architecture** / **Hexagonal Architecture**. Чітке розділення шарів, залежності спрямовані всередину (domain нічого не знає про інфраструктуру).

### Шари
app/
├── domain/              # Entities, Value Objects, Domain Services
├── application/         # Use Cases, DTOs, інтерфейси портів
├── infrastructure/      # Implementations: DB, SOPS, KMS, Git, GitHub
├── presentation/        # FastAPI routers, dependencies, middleware
└── admin/               # starlette-admin налаштування

### Обов'язкові патерни проєктування (використати явно)

1. **Repository Pattern** — абстракція над SQLAlchemy. `UserRepository`, `AuditLogRepository`, `RepositoryRepository` (так, плутанина назв — краще перейменувати на `GitRepoRepository`). Інтерфейс в `application/ports/`, реалізація в `infrastructure/persistence/`.

2. **Unit of Work** — транзакційна межа. Клас `UnitOfWork` обгортає сесію SQLAlchemy, всі репозиторії отримують сесію через нього. `async with uow: ... await uow.commit()`.

3. **Dependency Injection** — через FastAPI `Depends()`. Створити `app/presentation/dependencies.py` з фабриками. Для складніших випадків — контейнер на `dependency-injector` (опціонально, якщо не ускладнить).

4. **Strategy Pattern** — для секрет-провайдерів. Абстрактний клас `SecretProvider` з методами `encrypt`/`decrypt`/`validate`. Реалізація `SopsKmsProvider`. Це дозволить у майбутньому додати `VaultProvider`, `PlainYamlProvider` без зміни use cases.

5. **Factory Pattern** — для створення `SecretProvider` на основі конфігурації репозиторія (який KMS-ключ, який регіон).

6. **Command Pattern / Use Case** — кожна бізнес-операція це окремий клас з методом `execute()`. Приклади: `DecryptSecretUseCase`, `UpdateAndCommitSecretUseCase`, `CreatePullRequestUseCase`. Use case приймає всі залежності через constructor injection.

7. **Observer Pattern / Domain Events** — для audit log. Коли відбувається доменна подія (SecretDecrypted, SecretUpdated, PullRequestCreated), вона публікується на event bus, а `AuditLogHandler` підписаний і записує в БД. Це дозволяє не забруднювати use cases логікою аудиту.

8. **Decorator Pattern** — для авторизації, rate limiting, логування. Наприклад, `@require_permission("secret:read", resource="namespace")` декоратор на роутерах.

9. **Singleton** — для інфраструктурних клієнтів (BotoClient, Redis pool). Через DI-контейнер, не через глобальні змінні.

10. **Specification Pattern** (опціонально, бонус) — для складних запитів до audit log: `AuditLogByUserSpec & AuditLogInDateRangeSpec`.

### ООП-принципи (SOLID)

- Всі інтерфейси портів — через `abc.ABC` або `typing.Protocol`
- Використати `@dataclass` для Value Objects (наприклад, `SecretPath`, `KmsKeyArn`, `GitBranchName`) з валідацією в `__post_init__`
- Domain entities — звичайні класи з інкапсульованим станом, не anemic models
- Жодних статичних методів для бізнес-логіки
- Мінімум `Optional` — використовувати Null Object або Result pattern

## Модель даних (PostgreSQL)

Таблиці (обов'язковий мінімум):

- `users` — id (UUID), email, password_hash, full_name, is_active, created_at
- `roles` — id, name (unique), description  
- `user_roles` — many-to-many
- `permissions` — id, resource_pattern (e.g., `namespace:prod-*`), action (read/write/approve)
- `role_permissions` — many-to-many
- `git_repositories` — id, name, github_owner, github_repo, default_branch, kms_key_arn, kms_region, is_active
- `user_repository_access` — явний маппінг користувач-репозиторій (опційно, якщо не через RBAC)
- `secret_files` — id, repository_id, file_path (e.g., `charts/app/values-prod.yaml`), last_commit_sha, last_modified_at
- `pull_requests` — id, secret_file_id, github_pr_number, github_pr_url, status (open/merged/closed), author_id, created_at
- `audit_log` — id, user_id, action, resource_type, resource_id, metadata (JSONB), ip_address, created_at, request_id
- `api_keys` (опційно) — для CLI/CI-CD інтеграції

Міграції через Alembic з автогенерацією. В міграції має бути seed для базових ролей (Admin, Editor, Viewer) і тестового адміна.

## REST API (ендпоінти)

### Auth
- `POST /api/v1/auth/login` — JWT за email+password
- `POST /api/v1/auth/refresh` — refresh token
- `POST /api/v1/auth/logout` — blacklist token у Redis

### Users (admin only, але додатково до starlette-admin)
- `GET /api/v1/users` — список з pagination
- `POST /api/v1/users` — створити
- `PATCH /api/v1/users/{id}` — оновити
- `DELETE /api/v1/users/{id}` — деактивувати (soft delete)

### Repositories
- `GET /api/v1/repositories` — список доступних поточному юзеру
- `POST /api/v1/repositories` — зареєструвати новий Git-репо в системі
- `POST /api/v1/repositories/{id}/sync` — оновити локальний кеш файлів з Git

### Secrets (core)
- `GET /api/v1/repositories/{id}/secrets` — список SOPS-файлів у репо
- `GET /api/v1/repositories/{id}/secrets/{path}` — отримати декриптований вміст (з перевіркою `secret:read` permission)
- `PUT /api/v1/repositories/{id}/secrets/{path}` — оновити вміст, створити branch і PR, НЕ мерджити
- `GET /api/v1/repositories/{id}/secrets/{path}/history` — git log для файлу
- `POST /api/v1/repositories/{id}/secrets/{path}/validate` — перевірити YAML без коміту

### Pull Requests
- `GET /api/v1/pull-requests` — список PR-ів зроблених через систему
- `POST /api/v1/pull-requests/{id}/approve` — approve через API (якщо є `secret:approve` permission)

### Audit Log
- `GET /api/v1/audit-log` — з фільтрами (user, action, date range, resource)

### Health & Metrics
- `GET /health/live` — liveness probe
- `GET /health/ready` — readiness (перевіряє БД, Redis, KMS доступність)
- `GET /metrics` — Prometheus

## Бізнес-логіка: ключові сценарії

### Сценарій 1: Декрипт секрету
1. Юзер робить `GET /api/v1/repositories/{id}/secrets/{path}`
2. Auth middleware перевіряє JWT, отримує `user_id`
3. Permission middleware перевіряє через Casbin, чи має юзер `secret:read` на `namespace:{path}`
4. `GetSecretUseCase.execute()`:
   - Через `GitRepoService` робить shallow clone в ephemeral tmp-директорію (або використовує кешовану)
   - Читає файл, перевіряє чи це SOPS-файл (наявність `sops:` metadata блоку)
   - Викликає `SopsKmsProvider.decrypt(file_content)` — subprocess `sops --decrypt`
   - Декриптований вміст повертається як JSON (parsed YAML)
5. Event `SecretDecrypted` публікується, `AuditLogHandler` записує подію
6. Відповідь юзеру

### Сценарій 2: Оновлення секрету з PR
1. Юзер `PUT /api/v1/repositories/{id}/secrets/{path}` з новим вмістом
2. Permission: `secret:write`
3. `UpdateSecretUseCase.execute()`:
   - Acquire Redis lock на `repo:{id}:file:{path}` (уникнути race conditions)
   - Clone репо, checkout нового branch `sops-edit/{user}/{timestamp}`
   - Валідація YAML схеми (опційно, якщо схема зареєстрована для файлу)
   - Якщо файл був SOPS — викликати `sops --encrypt` на новому вмісті
   - Git commit з message `chore(secrets): update {path} by {user}` і подписом автора
   - Push branch
   - Через GitHub API створити PR у `default_branch`
   - Зберегти запис у `pull_requests` таблиці
   - Release lock
4. Events: `SecretUpdated`, `PullRequestCreated`
5. Повернути юзеру `pr_url`

### Сценарій 3: Аудит
- Кожна дія (successful чи failed) пише в audit_log асинхронно через event bus
- Metadata в JSONB: IP, user-agent, request_id, попередній і новий SHA, diff summary (не самі значення секретів!)
- Audit log **не містить декриптованих значень** — тільки метадані

## RBAC-модель

Використовуємо Casbin з RBAC моделлю з resource-patterns.

Приклад політики:
p, admin, , *
p, editor, namespace:dev-, secret:*
p, editor, namespace:prod-, secret:read
p, approver, namespace:prod-, secret:approve
p, viewer, *, secret:read
g, alice, admin
g, bob, editor

Permissions інтегрувати з DB (adapter для Casbin який читає з Postgres), щоб можна було міняти через admin panel без рестарту.

## Security requirements

- Всі секрети в env/config — через environment variables, прочитані через Pydantic `BaseSettings`
- GitHub token зберігати як Kubernetes Secret (у prod), для локального dev — в `.env` (додати в `.gitignore`)
- SQL injection — виключено через SQLAlchemy ORM
- Валідація всіх inputs через Pydantic
- Rate limiting на `/auth/login` (5 спроб на IP на хвилину) через Redis
- CORS налаштований з whitelist origins
- Security headers через middleware (HSTS, X-Frame-Options, CSP)
- Audit log immutable: тригер PostgreSQL який забороняє UPDATE/DELETE на `audit_log`
- Паролі через bcrypt з cost=12
- JWT з short TTL (15 хв access, 7 днів refresh)

## Docker і deployment

### Dockerfile (multi-stage)
Stage 1 (builder):

FROM python:3.12-slim
Встановити build-залежності (gcc, libpq-dev)
Встановити uv/poetry
Встановити залежності у venv

Stage 2 (runtime):

FROM python:3.12-slim
Встановити лише runtime залежності (libpq5, ca-certificates, git, sops бінарник)
Скопіювати venv з builder
Скопіювати код
USER non-root (uid 1001)
HEALTHCHECK через curl або власний endpoint
ENTRYPOINT ["uvicorn", "app.main:app", ...]


Важливо: sops бінарник завантажити з GitHub releases на етапі builder, скопіювати в runtime. Версія pinned (напр. `v3.8.1`).

### docker-compose.yml

Сервіси:
- `api` — основний FastAPI сервіс
- `postgres:16-alpine` — з volumed даними і healthcheck
- `redis:7-alpine` — з persistence
- `localstack` — для емуляції AWS KMS локально
- `adminer` (опційно) — для перегляду БД

Мережі, volumes, depends_on з condition: service_healthy, env_file для кожного сервісу.

Додатково — `docker-compose.override.yml` для dev-режиму з hot reload (`uvicorn --reload`, bind mounts).

## CI/CD (GitHub Actions)

Workflow `.github/workflows/ci.yml`:
- Jobs: `lint` (ruff, mypy), `test` (pytest з testcontainers), `build` (docker build з кешем)
- Trigger: push, pull_request
- Використати твій стиль з роботи — reusable workflows, composite actions якщо треба

Workflow `release.yml`:
- Tag-based, publish Docker image у GitHub Container Registry

## Тестування

- Unit tests: для use cases і domain logic, з моками репозиторіїв
- Integration tests: з testcontainers (справжній Postgres + LocalStack)
- E2E tests: запустити повний docker-compose, ганяти через `httpx` проти `localhost:8000`
- Обов'язкові сценарії:
  - Повний цикл: login → list repos → get secret → update secret → перевірити що PR створено (мок GitHub API)
  - RBAC: юзер без permission отримує 403
  - Concurrent update: два PUT на один файл — один успіх, другий або чекає локу або отримує 409
  - SOPS roundtrip: encrypt → decrypt → отримати той самий вміст
  - Audit log: після кожної дії перевірити запис у БД

## Документація

- README.md з: опис, quickstart (docker-compose up), архітектурна діаграма (Mermaid), список endpoints, посилання на `/docs`
- ARCHITECTURE.md з детальним описом шарів, патернів, обгрунтуванням рішень
- OpenAPI spec експортувати у `docs/openapi.yaml` (згенерувати з FastAPI)
- Діаграми: C4 model (Context, Container, Component) у `docs/diagrams/` (PlantUML або Mermaid)
- ADR (Architecture Decision Records) у `docs/adr/` — мінімум 5 записів: "Чому Clean Architecture", "Чому SOPS через subprocess", "Чому Casbin для RBAC", "Чому starlette-admin", "Чому PostgreSQL"

## Структура проєкту (фінальна)
sops-service/
├── app/
│   ├── init.py
│   ├── main.py
│   ├── config.py
│   ├── domain/
│   │   ├── entities/
│   │   ├── value_objects/
│   │   ├── events/
│   │   └── exceptions.py
│   ├── application/
│   │   ├── ports/          # interfaces
│   │   ├── use_cases/
│   │   ├── dtos/
│   │   └── event_bus.py
│   ├── infrastructure/
│   │   ├── persistence/    # SQLAlchemy models, repos, UoW
│   │   ├── sops/           # SopsKmsProvider
│   │   ├── git/            # GitService
│   │   ├── github/         # GitHubApiClient
│   │   ├── aws/            # KMS client
│   │   ├── redis/          # cache, locks
│   │   └── auth/           # JWT, password hashing
│   ├── presentation/
│   │   ├── api/v1/routers/
│   │   ├── web/            # Jinja pages
│   │   ├── dependencies.py
│   │   ├── middleware/
│   │   └── exception_handlers.py
│   └── admin/              # starlette-admin config
├── migrations/             # Alembic
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── docs/
├── deploy/
│   ├── helm/               # Helm chart для k8s deployment
│   └── k8s/
├── .github/workflows/
├── Dockerfile
├── docker-compose.yml
├── docker-compose.override.yml
├── pyproject.toml
├── alembic.ini
├── .env.example
└── README.md

## Порядок виконання (критично важливо)

Будуй поетапно, не намагайся зробити все одразу. Після кожного етапу — робочий код з тестами.

**Phase 1: Foundation**
- Скелет проєкту, pyproject.toml, Dockerfile, docker-compose
- FastAPI app з health endpoints
- PostgreSQL підключення, базова міграція (users, roles)
- JWT auth, login/refresh endpoints
- Тести: аутентифікація

**Phase 2: Domain core**
- Domain entities, value objects
- Ports (interfaces), UoW pattern
- Repository implementations
- Event bus skeleton

**Phase 3: RBAC**
- Casbin integration
- Permissions middleware/decorator
- User/role management endpoints

**Phase 4: Git integration**
- GitService (clone, checkout, commit, push)
- GitHubApiClient (PR creation)
- Repository registration endpoints

**Phase 5: SOPS core**
- SopsKmsProvider (subprocess wrapper)
- Get/update secret use cases
- Secrets API endpoints
- Redis locks

**Phase 6: Audit & observability**
- Domain events + AuditLogHandler
- Immutable audit_log table with triggers
- Prometheus metrics
- structlog setup

**Phase 7: Admin & UI**
- starlette-admin integration
- Jinja2 pages для secret editing
- Swagger UI polishing (descriptions, tags, examples)

**Phase 8: Polish**
- E2E tests
- Документація, ADR
- Helm chart
- CI/CD workflows

## Acceptance criteria (для приймання готового проєкту)

- [ ] `docker-compose up` піднімає все з нуля, API доступне на `:8000`
- [ ] `/docs` показує повну специфікацію
- [ ] Starlette-admin доступний на `/admin`
- [ ] Повний цикл login → decrypt secret → edit → create PR працює end-to-end
- [ ] RBAC блокує несанкціоновані дії з 403
- [ ] Audit log записує всі значущі дії
- [ ] Тести проходять, покриття ≥70%
- [ ] Лінтери (ruff, mypy --strict) без помилок
- [ ] Docker images < 300MB, non-root
- [ ] README містить working quickstart
- [ ] Мінімум 5 ADR заповнені

## Важливі застереження

- **Не ускладнювати**. Якщо можна стандартним рішенням — використовувати стандартне. Якщо комбінація двох патернів ускладнює код — брати один.
- **Типізація строга**. Всюди type hints, mypy --strict має проходити.
- **Async consistency**. Або все async, або все sync. Не мішати (крім субпроцесів — там через `asyncio.create_subprocess_exec`).
- **Конфігурація через env**. Жодних хардкодів URL, кредеів, ключів.
- **Логи без секретів**. В structured logs ніколи не писати декриптовані значення, навіть у DEBUG.
- **Git-операції** ізолювати в окремих tmp-директоріях per-request, не шарити робочу директорію.
- **Помилки** — доменні exception класи, централізований exception handler у FastAPI, юзеру повертати безпечні повідомлення (не internal details).

Почни з Phase 1. Створи pyproject.toml, базову структуру директорій, Dockerfile, docker-compose.yml, мінімальний FastAPI-додаток з `/health/live` і `/health/ready` ендпоінтами, а також підключенням до PostgreSQL. Після цього покажи мені структуру і я дам go на наступну фазу.
