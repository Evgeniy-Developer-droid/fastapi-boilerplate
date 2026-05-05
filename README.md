# FastAPI Boilerplate

A production-ready FastAPI boilerplate with PostgreSQL, Redis, JWT auth, background tasks, and more.

## Stack

| Layer | Technology |
|---|---|
| API | FastAPI |
| Database | PostgreSQL + SQLAlchemy (async) |
| Migrations | Alembic (async) |
| Auth | JWT (access + refresh tokens, httpOnly cookies) |
| Cache / Queue | Redis |
| Background tasks | TaskIQ |
| Admin panel | SQLAdmin |
| Templates | Jinja2 |
| Logging | Loguru |
| Tests | pytest + pytest-asyncio |
| Packaging | Poetry |
| CI | GitHub Actions |

## Quick start

```bash
# 1. Copy environment file
cp .env.example .env

# 2. Install dependencies
make install

# 3. Start infrastructure (PostgreSQL + Redis)
docker compose -f docker/docker-compose.dev.yml up db redis -d

# 4. Run migrations
make migrate

# 5. Start the API server
make dev

# 6. (Optional) Start the task worker
make worker
```

The API is available at <http://localhost:8000>.  
Swagger UI: <http://localhost:8000/docs>  
Admin panel: <http://localhost:8000/admin> (username: `admin`, password: value of `ADMIN_SECRET_KEY`)

## Running with Docker

```bash
# Production
cp .env.example .env   # edit as needed
docker compose -f docker/docker-compose.yml up --build

# Development (hot-reload)
docker compose -f docker/docker-compose.dev.yml up --build
```

## Running tests

```bash
make test
```

## Makefile targets

| Target | Description |
|---|---|
| `make install` | Install dependencies |
| `make dev` | Start dev server with hot-reload |
| `make worker` | Start TaskIQ worker |
| `make migrate` | Apply all pending migrations |
| `make migrate-auto msg="..."` | Auto-generate a new migration |
| `make downgrade` | Revert the last migration |
| `make test` | Run test suite with coverage |
| `make lint` | Run ruff linter |
| `make format` | Auto-format with ruff |
| `make docker-up` | Build & start all services |
| `make docker-down` | Stop and remove containers/volumes |

## Project structure

```
├── app/
│   ├── main.py              # FastAPI app factory & lifespan
│   ├── api/
│   │   ├── deps.py          # Shared dependencies (auth guards)
│   │   └── v1/
│   │       ├── router.py
│   │       └── endpoints/
│   │           ├── auth.py  # /register /login /logout /me /refresh
│   │           └── users.py # CRUD for users
│   ├── admin/               # SQLAdmin views & auth backend
│   ├── core/
│   │   └── security.py      # JWT helpers, password hashing
│   ├── db/
│   │   ├── base.py          # Declarative base
│   │   └── session.py       # Async engine & session factory
│   ├── models/              # SQLAlchemy ORM models
│   ├── pages/               # Jinja2 HTML page routes
│   ├── schemas/             # Pydantic request/response schemas
│   ├── services/            # Business logic layer
│   └── tasks/               # TaskIQ async tasks
├── config/
│   └── settings.py          # Pydantic-settings configuration
├── migrations/              # Alembic async migrations
├── templates/               # Jinja2 HTML templates
├── tests/                   # pytest test suite
├── docker/                  # Dockerfiles & compose files
└── .github/workflows/       # GitHub Actions CI
```
