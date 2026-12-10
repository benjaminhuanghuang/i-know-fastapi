# I Know FastAPI

A production-style task/workspace management API built to demonstrate modern FastAPI backend engineering: async I/O end to end, layered architecture, RBAC, JWT auth, background jobs, observability, and a real test/CI setup.

## Stack

- **FastAPI** + Python 3.13, fully typed (mypy strict)
- **SQLAlchemy 2.0** (async, `Mapped[]` style) + **Alembic** migrations
- **PostgreSQL** (asyncpg) + **Redis**
- **Arq** for background jobs / cron
- **structlog** structured logging + `/metrics` (Prometheus) + request-id middleware
- **uv** for dependency management, **Ruff** for lint/format, **mypy** strict
- **pytest** (async, sqlite in-memory for fast tests; testcontainers for real-PG integration tests)
- **Docker Compose** for local `api` + `worker` + `db` + `redis`
- GitHub Actions CI

## Architecture

```text
app/
  api/v1/           # thin routers — no business logic
  core/             # config, db session, security, exceptions, logging
  models/           # SQLAlchemy ORM models
  schemas/          # Pydantic DTOs (never expose ORM models directly)
  services/         # business logic + authorization checks
  repositories/      # data access, one per aggregate
  workers/          # Arq background tasks
```

Request flow: router → service (auth/business rules) → repository (DB access) → model. Services own transaction boundaries and raise typed domain exceptions (`app/core/exceptions.py`), which a global handler renders as RFC 7807 Problem Details.

## Features

- JWT access/refresh auth (`pyjwt` + `bcrypt`, no deprecated `python-jose`/`passlib`)
- Workspace-scoped RBAC (owner/admin/member)
- Cursor-based pagination on task listing
- Background job queue (Arq) with a cron example
- Structured JSON logs with request-id propagation
- `/healthz` and `/metrics` ops endpoints

## Running locally

```bash
cp .env.example .env
docker compose up -d db redis
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

Or run everything in containers: `docker compose up`.

## Development

```bash
make test        # pytest
make lint         # ruff check
make typecheck    # mypy --strict
make migrate      # alembic upgrade head
```
