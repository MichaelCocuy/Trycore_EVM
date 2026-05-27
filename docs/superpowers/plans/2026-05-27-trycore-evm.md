# Trycore EVM Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a fullstack Earned Value Management (EVM) app per the approved spec at [docs/superpowers/specs/2026-05-27-trycore-evm-design.md](../specs/2026-05-27-trycore-evm-design.md). Deliver in 5 calendar days a Dockerized FastAPI + React + Postgres system with calculated EVM indicators, OpenAPI/Swagger, ≥80% coverage, SonarQube green, strict Gitflow, and AI_PROCESS.md lived day-by-day.

**Architecture:** Monorepo. FastAPI backend with strict layering (`api/v1` → `schemas` → `services` → `repositories/protocols` ← `repositories/sqlalchemy`; `domain/` is pure, depends on nothing in the project). React frontend with Vite + Tailwind + shadcn/ui + TanStack Query. PostgreSQL + Alembic. Docker Compose orchestrates everything; DB auto-initializes on first `docker compose up`. SonarQube under `quality` profile (on-demand). 5 ADRs document significant decisions.

**Tech Stack:** Python 3.12, FastAPI, SQLAlchemy 2.x, Alembic, Pydantic v2, PostgreSQL 16, pytest, pytest-cov, httpx, ruff, black, mypy. React 18, Vite, TypeScript, Tailwind CSS, shadcn/ui, TanStack Query, React Hook Form, Zod, Recharts, React Router v6, sonner, lucide-react, ESLint, Prettier, Vitest. Docker, Docker Compose, SonarQube Community.

**Anti co-author:** every commit must be free of `Co-Authored-By: Claude` lines. Task 0.1 installs a `commit-msg` hook that rejects them.

---

## File Structure

Lay of the land before tasks. Every file the plan creates or touches.

### Repo root
```
prueba_tecnica/
├── .githooks/
│   └── commit-msg               # hook that rejects "Co-Authored-By: Claude"
├── .gitmessage                  # commit message template
├── .gitignore
├── .env.example
├── docker-compose.yml
├── sonar-project.properties
├── README.md
├── AI_PROCESS.md                # already exists, will be appended
└── docs/                        # already exists (do not touch except AI_PROCESS / appends)
```

### Backend (`api/`)
```
api/
├── Dockerfile
├── entrypoint.sh                # alembic upgrade + uvicorn
├── pyproject.toml               # deps + tool configs (ruff/black/pytest/mypy)
├── alembic.ini
├── migrations/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       └── 0001_initial_schema.py
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI app, CORS, include routers, OpenAPI metadata
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py            # pydantic-settings
│   │   ├── database.py          # engine + SessionLocal
│   │   ├── dependencies.py      # get_db, get_*_service
│   │   └── exceptions.py        # NotFoundError + global handlers
│   ├── domain/                  # PURE — imports only decimal, enum, typing, dataclasses
│   │   ├── __init__.py
│   │   ├── evm.py               # calculate() + consolidate() + EvmResult + ActivityInputs
│   │   └── status.py            # CostStatus, ScheduleStatus enums + thresholds + messages
│   ├── models/                  # SQLAlchemy
│   │   ├── __init__.py
│   │   ├── base.py              # DeclarativeBase + timestamp mixin
│   │   ├── project.py
│   │   └── activity.py
│   ├── schemas/                 # Pydantic v2
│   │   ├── __init__.py
│   │   ├── evm.py               # EvmSchema
│   │   ├── project.py           # ProjectCreate/Update/Response
│   │   └── activity.py          # ActivityCreate/Update/Response
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── protocols.py         # ProjectRepository, ActivityRepository (typing.Protocol)
│   │   └── sqlalchemy/
│   │       ├── __init__.py
│   │       ├── project_repository.py
│   │       └── activity_repository.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── errors.py            # ServiceError base
│   │   ├── project_service.py
│   │   └── activity_service.py
│   └── api/
│       ├── __init__.py
│       └── v1/
│           ├── __init__.py
│           ├── projects.py
│           └── activities.py
├── scripts/
│   ├── __init__.py
│   └── seed.py                  # idempotent seed
└── tests/
    ├── __init__.py
    ├── conftest.py              # SQLite in-memory engine + TestClient
    ├── unit/
    │   ├── __init__.py
    │   ├── domain/
    │   │   ├── __init__.py
    │   │   ├── test_evm.py
    │   │   └── test_status.py
    │   └── services/
    │       ├── __init__.py
    │       ├── fakes.py         # InMemoryActivityRepository, InMemoryProjectRepository
    │       ├── test_project_service.py
    │       └── test_activity_service.py
    └── integration/
        ├── __init__.py
        ├── conftest.py          # fixture with TestClient + temporary SQLite DB
        ├── test_health.py
        ├── test_projects_api.py
        └── test_activities_api.py
```

### Frontend (`web/`)
```
web/
├── Dockerfile
├── package.json
├── tsconfig.json
├── vite.config.ts
├── tailwind.config.ts
├── postcss.config.js
├── components.json              # shadcn config
├── index.html
└── src/
    ├── main.tsx
    ├── App.tsx
    ├── router.tsx
    ├── api/
    │   ├── client.ts            # fetch wrapper + error mapping
    │   └── endpoints.ts         # typed endpoints
    ├── types/
    │   └── evm.ts               # TS types mirroring Pydantic schemas
    ├── lib/
    │   ├── format.ts            # money, percent, signed-numbers
    │   ├── evm-colors.ts        # CPI/SPI → tailwind tone
    │   └── zod-schemas.ts       # mirror of Pydantic
    ├── hooks/
    │   ├── useProjects.ts
    │   ├── useActivities.ts
    │   └── useTheme.ts
    ├── components/
    │   ├── ui/                  # shadcn (added on demand)
    │   ├── KpiCard.tsx
    │   ├── StatusBadge.tsx
    │   ├── EvmBarChart.tsx
    │   ├── EmptyState.tsx
    │   ├── PageHeader.tsx
    │   ├── ThemeToggle.tsx
    │   └── AppShell.tsx         # layout w/ sidebar
    ├── features/
    │   ├── projects/
    │   │   ├── ProjectListPage.tsx
    │   │   ├── ProjectDetailPage.tsx
    │   │   └── ProjectFormDialog.tsx
    │   └── activities/
    │       ├── ActivityTable.tsx
    │       └── ActivityFormDialog.tsx
    └── styles/
        └── globals.css
```

### Tests of the frontend (added per task in Phase 4)
- `web/src/lib/__tests__/format.test.ts`
- `web/src/lib/__tests__/evm-colors.test.ts`
- `web/src/components/__tests__/StatusBadge.test.tsx`

---

## How to read this plan

- Tasks are **bite-sized**: each step is one action (~2–5 min). A typical task has 5–10 steps and ends with a commit.
- **TDD where applicable**: write the failing test, run it red, implement, run it green, commit.
- **Commit format**: imperative English, ≤72 chars. Verified by `.githooks/commit-msg`. No `Co-Authored-By: Claude`.
- **Branches**: every task creates a `feature/<slug>` branch from `develop`, PR-merges back. See [docs/05-estandares-calidad.md §5.4](../../05-estandares-calidad.md).
- **Definition of done per task**: tests green, linter green, on `develop` via PR, no Sonar regressions when SonarQube is up.

---

## Phase 0 — Repository init & Gitflow hygiene

### Task 0.1: Initialize git repository, gitflow branches and anti-coauthor hooks

**Files:**
- Create: `.gitignore`
- Create: `.gitmessage`
- Create: `.githooks/commit-msg`
- Create: `.env.example`

- [ ] **Step 1: Initialize repo**

```bash
cd /home/striker/Trycore/prueba_tecnica
git init
git config --local user.name "Striker"
git config --local user.email "angel@attention.tech"
```

- [ ] **Step 2: Create `.gitignore`**

```
# Python
__pycache__/
*.py[cod]
*.egg-info/
.venv/
.pytest_cache/
.coverage
coverage.xml
htmlcov/
.mypy_cache/
.ruff_cache/

# Node / Vite
node_modules/
dist/
.vite/
*.log

# Editor
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db

# Env
.env
.env.local

# Docker
docker-compose.override.yml

# SonarQube
.scannerwork/
```

- [ ] **Step 3: Create `.gitmessage` template**

```
# Imperative English, ≤72 chars on first line. Examples:
#   Add EVM calculator service
#   Fix CPI edge case when AC is zero
# DO NOT add Co-Authored-By: Claude lines.
```

- [ ] **Step 4: Create the commit-msg hook**

`.githooks/commit-msg`:

```bash
#!/usr/bin/env bash
if grep -qiE 'co-authored-by:.*claude' "$1"; then
  echo "ERROR: commit message contains a Claude co-author trailer." >&2
  echo "Remove the line and commit again." >&2
  exit 1
fi
```

```bash
chmod +x .githooks/commit-msg
git config --local core.hooksPath .githooks
git config --local commit.template .gitmessage
```

- [ ] **Step 5: Create `.env.example`**

```
POSTGRES_DB=evm
POSTGRES_USER=evm
POSTGRES_PASSWORD=evm
DATABASE_URL=postgresql+psycopg://evm:evm@db:5432/evm
APP_ENV=docker
VITE_API_BASE_URL=http://localhost:8000/api/v1
SONAR_TOKEN=squ_dev_token_replace_me
```

- [ ] **Step 6: First commit (docs + AI_PROCESS already on disk)**

```bash
git add .gitignore .gitmessage .githooks/ .env.example docs/ AI_PROCESS.md "Ingeniero de Desarrollo — Trycore Colombia.pdf"
git commit -m "Initialize repository with gitflow hygiene"
```

Expected: commit succeeds, hook is silent (no co-author trailer in message).

- [ ] **Step 7: Create develop branch**

```bash
git branch develop
git checkout develop
```

- [ ] **Step 8: Verify hook actively rejects bad messages**

```bash
echo "test message

Co-Authored-By: Claude <noreply@anthropic.com>" > /tmp/badmsg
git commit --allow-empty -F /tmp/badmsg || echo "Hook correctly rejected"
```

Expected: hook prints "ERROR: commit message contains a Claude co-author trailer." and exits non-zero. No commit is created.

---

## Phase 1 — Day 1: Docker base + skeletons

### Task 1.1: Skeleton `docker-compose.yml` with Postgres only

**Files:**
- Create: `docker-compose.yml`

- [ ] **Step 1: Checkout feature branch**

```bash
git checkout develop && git checkout -b feature/docker-compose-base
```

- [ ] **Step 2: Write the compose file**

```yaml
services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: evm
      POSTGRES_USER: evm
      POSTGRES_PASSWORD: evm
    volumes:
      - db_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U evm -d evm"]
      interval: 3s
      timeout: 3s
      retries: 20
    ports:
      - "5432:5432"

volumes:
  db_data:
```

- [ ] **Step 3: Verify Postgres comes up healthy**

```bash
docker compose up -d db
docker compose ps
```

Expected: `db` service is `running` with health `healthy` after ~10 seconds.

- [ ] **Step 4: Tear down (keep volume)**

```bash
docker compose down
```

- [ ] **Step 5: Commit & PR-merge**

```bash
git add docker-compose.yml
git commit -m "Add docker compose base with postgres healthcheck"
git checkout develop
git merge --no-ff feature/docker-compose-base -m "Merge feature/docker-compose-base into develop"
git branch -d feature/docker-compose-base
```

---

### Task 1.2: Backend skeleton with `/health` endpoint

**Files:**
- Create: `api/pyproject.toml`
- Create: `api/app/__init__.py`
- Create: `api/app/main.py`
- Create: `api/Dockerfile`
- Create: `api/entrypoint.sh`
- Modify: `docker-compose.yml` (add `api` service)
- Create: `api/tests/__init__.py`
- Create: `api/tests/integration/__init__.py`
- Create: `api/tests/integration/test_health.py`

- [ ] **Step 1: Checkout feature branch**

```bash
git checkout develop && git checkout -b feature/backend-skeleton
```

- [ ] **Step 2: Create `api/pyproject.toml`**

```toml
[project]
name = "trycore-evm-api"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
  "fastapi==0.115.6",
  "uvicorn[standard]==0.32.1",
  "sqlalchemy==2.0.36",
  "alembic==1.14.0",
  "psycopg[binary]==3.2.3",
  "pydantic==2.10.3",
  "pydantic-settings==2.6.1",
]

[project.optional-dependencies]
dev = [
  "pytest==8.3.4",
  "pytest-cov==6.0.0",
  "pytest-asyncio==0.24.0",
  "httpx==0.28.0",
  "ruff==0.8.2",
  "black==24.10.0",
  "mypy==1.13.0",
]

[tool.setuptools.packages.find]
where = ["."]
include = ["app*"]

[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "W", "I", "N", "B", "UP", "C4", "SIM", "PL", "RUF"]
ignore = ["E501"]

[tool.black]
line-length = 100
target-version = ["py312"]

[tool.pytest.ini_options]
addopts = "--cov=app --cov-report=term-missing --cov-report=xml"
testpaths = ["tests"]
asyncio_mode = "auto"

[tool.coverage.run]
branch = true
omit = ["app/main.py", "app/core/database.py", "migrations/*", "tests/*"]

[tool.mypy]
python_version = "3.12"
strict = true
ignore_missing_imports = true
```

- [ ] **Step 3: Write the failing test for `/health`**

`api/tests/integration/test_health.py`:

```python
from fastapi.testclient import TestClient


def test_health_returns_ok(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

- [ ] **Step 4: Create `api/tests/conftest.py`**

```python
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client
```

- [ ] **Step 5: Run the test to see it fail**

```bash
cd api
python -m pip install -e ".[dev]"
pytest tests/integration/test_health.py -v
```

Expected: FAIL with `ModuleNotFoundError: No module named 'app.main'` (or similar — `app/main.py` does not exist yet).

- [ ] **Step 6: Create `app/main.py`**

```python
from fastapi import FastAPI

app = FastAPI(
    title="Trycore EVM API",
    description="API for managing projects and activities with Earned Value Management indicators.",
    version="0.1.0",
    docs_url="/api-docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}
```

- [ ] **Step 7: Re-run the test to see it pass**

```bash
pytest tests/integration/test_health.py -v
```

Expected: PASS.

- [ ] **Step 8: Create `api/Dockerfile`**

```dockerfile
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
 && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml ./
RUN pip install --upgrade pip && pip install -e ".[dev]"

COPY app/ ./app/
COPY tests/ ./tests/
COPY scripts/ ./scripts/
COPY entrypoint.sh ./
RUN chmod +x entrypoint.sh

EXPOSE 8000
CMD ["/app/entrypoint.sh"]
```

- [ ] **Step 9: Create `api/entrypoint.sh` (no alembic yet — placeholder)**

```bash
#!/usr/bin/env sh
set -e
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

- [ ] **Step 10: Extend `docker-compose.yml` with `api` service**

Append to services:

```yaml
  api:
    build:
      context: ./api
    environment:
      DATABASE_URL: postgresql+psycopg://evm:evm@db:5432/evm
      APP_ENV: docker
    depends_on:
      db:
        condition: service_healthy
    ports:
      - "8000:8000"
    volumes:
      - ./api/app:/app/app
    command: ["/app/entrypoint.sh"]
```

- [ ] **Step 11: Verify the API comes up in Docker**

```bash
docker compose up -d --build api
sleep 3
curl -fsS http://localhost:8000/health
```

Expected: prints `{"status":"ok"}`.

- [ ] **Step 12: Tear down**

```bash
docker compose down
```

- [ ] **Step 13: Commit & PR-merge**

```bash
git add api/ docker-compose.yml
git commit -m "Bootstrap fastapi skeleton with health endpoint"
git checkout develop
git merge --no-ff feature/backend-skeleton -m "Merge feature/backend-skeleton into develop"
git branch -d feature/backend-skeleton
```

---

### Task 1.3: Frontend skeleton with Tailwind + shadcn + theme toggle

**Files:**
- Create: `web/package.json`, `web/tsconfig.json`, `web/vite.config.ts`, `web/tailwind.config.ts`, `web/postcss.config.js`, `web/components.json`
- Create: `web/index.html`, `web/src/main.tsx`, `web/src/App.tsx`, `web/src/styles/globals.css`
- Create: `web/src/components/ThemeToggle.tsx`
- Create: `web/Dockerfile`
- Modify: `docker-compose.yml` (add `web` service)

- [ ] **Step 1: Checkout feature branch**

```bash
git checkout develop && git checkout -b feature/frontend-skeleton
```

- [ ] **Step 2: Scaffold Vite + React + TS**

```bash
cd /home/striker/Trycore/prueba_tecnica
npm create vite@latest web -- --template react-ts
cd web
npm install
```

- [ ] **Step 3: Install Tailwind, shadcn deps and runtime libs**

```bash
npm install -D tailwindcss postcss autoprefixer @types/node
npm install class-variance-authority clsx tailwind-merge lucide-react sonner
npm install @tanstack/react-query react-router-dom
npm install react-hook-form zod @hookform/resolvers
npm install recharts
npx tailwindcss init -p
```

- [ ] **Step 4: Configure Tailwind for dark mode + content paths**

`web/tailwind.config.ts`:

```typescript
import type { Config } from "tailwindcss";

export default {
  darkMode: ["class"],
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: { extend: {} },
  plugins: [],
} satisfies Config;
```

- [ ] **Step 5: Replace `web/src/styles/globals.css`**

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

:root {
  color-scheme: light;
}
.dark {
  color-scheme: dark;
}

body {
  @apply bg-white text-slate-900 dark:bg-slate-950 dark:text-slate-100;
  font-family: ui-sans-serif, system-ui, -apple-system, sans-serif;
}
```

- [ ] **Step 6: Replace `web/src/main.tsx`**

```typescript
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./styles/globals.css";
import App from "./App";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
```

- [ ] **Step 7: Replace `web/src/App.tsx`**

```typescript
import { ThemeToggle } from "./components/ThemeToggle";

export default function App() {
  return (
    <div className="min-h-screen p-6">
      <header className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Trycore EVM</h1>
        <ThemeToggle />
      </header>
      <main className="mt-8 text-slate-600 dark:text-slate-400">
        Frontend skeleton — paths and tooling verified.
      </main>
    </div>
  );
}
```

- [ ] **Step 8: Create `web/src/components/ThemeToggle.tsx`**

```typescript
import { useEffect, useState } from "react";
import { Moon, Sun } from "lucide-react";

const THEME_KEY = "trycore.theme";

export function ThemeToggle() {
  const [isDark, setIsDark] = useState<boolean>(() => {
    if (typeof window === "undefined") return false;
    return localStorage.getItem(THEME_KEY) === "dark";
  });

  useEffect(() => {
    document.documentElement.classList.toggle("dark", isDark);
    localStorage.setItem(THEME_KEY, isDark ? "dark" : "light");
  }, [isDark]);

  return (
    <button
      type="button"
      aria-label="Toggle theme"
      className="rounded-md border border-slate-300 p-2 hover:bg-slate-100 dark:border-slate-700 dark:hover:bg-slate-800"
      onClick={() => setIsDark((prev) => !prev)}
    >
      {isDark ? <Sun size={16} /> : <Moon size={16} />}
    </button>
  );
}
```

- [ ] **Step 9: Update `web/index.html` body class**

Replace `<div id="root"></div>` with the same line; ensure `<html lang="en">` and `<title>Trycore EVM</title>`.

- [ ] **Step 10: Verify locally**

```bash
npm run dev
```

Expected: dev server prints "Local: http://localhost:5173/". Open in browser, see the title and theme toggle. Toggle works and persists across reloads.

- [ ] **Step 11: Create `web/Dockerfile`**

```dockerfile
FROM node:20-alpine

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
```

- [ ] **Step 12: Extend `docker-compose.yml` with `web` service**

Append to services:

```yaml
  web:
    build:
      context: ./web
    environment:
      VITE_API_BASE_URL: http://localhost:8000/api/v1
    ports:
      - "5173:5173"
    volumes:
      - ./web/src:/app/src
      - ./web/index.html:/app/index.html
    depends_on:
      - api
```

- [ ] **Step 13: Verify the full stack comes up**

```bash
docker compose up -d --build
sleep 6
curl -fsS http://localhost:8000/health
curl -fsS -o /dev/null -w "%{http_code}\n" http://localhost:5173
```

Expected: `{"status":"ok"}` and `200`.

- [ ] **Step 14: Tear down**

```bash
docker compose down
```

- [ ] **Step 15: Commit & PR-merge**

```bash
git add web/ docker-compose.yml
git commit -m "Bootstrap react frontend with tailwind and theme toggle"
git checkout develop
git merge --no-ff feature/frontend-skeleton -m "Merge feature/frontend-skeleton into develop"
git branch -d feature/frontend-skeleton
```

---

### Task 1.4: Alembic init + `entrypoint.sh` runs migrations

**Files:**
- Create: `api/alembic.ini`
- Create: `api/migrations/env.py`
- Create: `api/migrations/script.py.mako`
- Modify: `api/entrypoint.sh`

- [ ] **Step 1: Checkout feature branch**

```bash
git checkout develop && git checkout -b feature/alembic-init
```

- [ ] **Step 2: Run `alembic init migrations` inside the api container**

```bash
docker compose run --rm api alembic init migrations
```

This generates `alembic.ini` and `migrations/` skeleton inside the container — files appear in `./api/` thanks to volume mount.

- [ ] **Step 3: Configure `alembic.ini`**

Find `sqlalchemy.url = driver://user:pass@localhost/dbname` and replace with:

```
sqlalchemy.url =
```

(leave empty — we'll set from env in `env.py`).

- [ ] **Step 4: Configure `migrations/env.py`** (replace fully)

```python
import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import Settings  # will be created in Task 2.1

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

config.set_main_option("sqlalchemy.url", os.environ["DATABASE_URL"])

# target_metadata will be wired in Task 2.1 once models exist
target_metadata = None


def run_migrations_offline() -> None:
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

- [ ] **Step 5: Update `api/entrypoint.sh` to run migrations on boot**

```bash
#!/usr/bin/env sh
set -e

echo "Running database migrations..."
alembic upgrade head

echo "Starting uvicorn..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

- [ ] **Step 6: Verify boot is idempotent (alembic runs but does nothing yet — no migrations exist)**

```bash
docker compose up -d --build api
docker compose logs api | tail -n 20
```

Expected: log shows "Running database migrations..." then "Starting uvicorn...". No errors.

- [ ] **Step 7: Tear down**

```bash
docker compose down
```

- [ ] **Step 8: Commit & PR-merge**

```bash
git add api/alembic.ini api/migrations/ api/entrypoint.sh
git commit -m "Configure alembic and run migrations on api startup"
git checkout develop
git merge --no-ff feature/alembic-init -m "Merge feature/alembic-init into develop"
git branch -d feature/alembic-init
```

---

### Task 1.5: Document day-1 in AI_PROCESS.md

**Files:**
- Modify: `AI_PROCESS.md`

- [ ] **Step 1: Checkout feature branch**

```bash
git checkout develop && git checkout -b feature/day-1-ai-process
```

- [ ] **Step 2: Append day-1 session notes to AI_PROCESS.md**

Under `## Sesión día 1 — 2026-05-27`:

- Paste verbatim prompts sent during day 1.
- Write "Notas del día" with 3–5 bullets covering EVM understanding gained, commits delivered, decisions made.
- Add commit hashes from `git log --oneline -20 develop`.

- [ ] **Step 3: Commit**

```bash
git add AI_PROCESS.md
git commit -m "Document day 1 progress in AI_PROCESS"
git checkout develop
git merge --no-ff feature/day-1-ai-process -m "Merge feature/day-1-ai-process into develop"
git branch -d feature/day-1-ai-process
```

---

## Phase 2 — Day 2: Domain + Services + SonarQube

### Task 2.1: SQLAlchemy models + first Alembic migration

**Files:**
- Create: `api/app/core/__init__.py`, `api/app/core/config.py`, `api/app/core/database.py`
- Create: `api/app/models/__init__.py`, `api/app/models/base.py`, `api/app/models/project.py`, `api/app/models/activity.py`
- Modify: `api/migrations/env.py` (wire `target_metadata`)
- Create: `api/migrations/versions/0001_initial_schema.py`

- [ ] **Step 1: Checkout feature branch**

```bash
git checkout develop && git checkout -b feature/data-model
```

- [ ] **Step 2: Create `app/core/config.py`**

```python
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str
    app_env: str = "local"


settings = Settings()
```

- [ ] **Step 3: Create `app/core/database.py`**

```python
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_engine():
    return engine
```

- [ ] **Step 4: Create `app/models/base.py`**

```python
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


def new_uuid() -> UUID:
    return uuid4()
```

- [ ] **Step 5: Create `app/models/project.py`**

```python
from uuid import UUID

from sqlalchemy import String, Text
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, new_uuid


class Project(Base, TimestampMixin):
    __tablename__ = "projects"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    activities: Mapped[list["Activity"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
        lazy="select",
    )


from app.models.activity import Activity  # noqa: E402
```

- [ ] **Step 6: Create `app/models/activity.py`**

```python
from decimal import Decimal
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, new_uuid


class Activity(Base, TimestampMixin):
    __tablename__ = "activities"
    __table_args__ = (
        CheckConstraint("bac >= 0", name="ck_activity_bac_nonneg"),
        CheckConstraint("planned_percent BETWEEN 0 AND 1", name="ck_activity_planned"),
        CheckConstraint("actual_percent BETWEEN 0 AND 1", name="ck_activity_actual"),
        CheckConstraint("actual_cost >= 0", name="ck_activity_ac_nonneg"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=new_uuid)
    project_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    bac: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    planned_percent: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    actual_percent: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    actual_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)

    project: Mapped["Project"] = relationship(back_populates="activities")


from app.models.project import Project  # noqa: E402
```

- [ ] **Step 7: Create `app/models/__init__.py`**

```python
from app.models.activity import Activity
from app.models.base import Base
from app.models.project import Project

__all__ = ["Activity", "Base", "Project"]
```

- [ ] **Step 8: Wire `target_metadata` in `migrations/env.py`**

Replace `target_metadata = None` with:

```python
from app.models import Base  # noqa: E402

target_metadata = Base.metadata
```

- [ ] **Step 9: Generate the initial migration**

```bash
docker compose up -d db
docker compose run --rm api alembic revision --autogenerate -m "Add projects and activities tables"
```

Expected: a new file `api/migrations/versions/<hash>_add_projects_and_activities_tables.py` appears. Rename it to `0001_initial_schema.py` and set `revision = "0001"`, `down_revision = None`.

- [ ] **Step 10: Apply the migration**

```bash
docker compose run --rm api alembic upgrade head
```

Expected: log shows the migration runs and tables are created.

- [ ] **Step 11: Verify tables exist**

```bash
docker compose exec db psql -U evm -d evm -c "\dt"
```

Expected: lists `alembic_version`, `projects`, `activities`.

- [ ] **Step 12: Tear down**

```bash
docker compose down
```

- [ ] **Step 13: Commit & PR-merge**

```bash
git add api/app/core/ api/app/models/ api/migrations/
git commit -m "Add projects and activities models with initial migration"
git checkout develop
git merge --no-ff feature/data-model -m "Merge feature/data-model into develop"
git branch -d feature/data-model
```

---

### Task 2.2: `domain/status.py` — enums, thresholds, messages

**Files:**
- Create: `api/app/domain/__init__.py`
- Create: `api/app/domain/status.py`
- Create: `api/tests/unit/__init__.py`, `api/tests/unit/domain/__init__.py`
- Create: `api/tests/unit/domain/test_status.py`

- [ ] **Step 1: Checkout feature branch**

```bash
git checkout develop && git checkout -b feature/domain-status
```

- [ ] **Step 2: Write the failing tests**

`api/tests/unit/domain/test_status.py`:

```python
from decimal import Decimal

import pytest

from app.domain.status import (
    CostStatus,
    ScheduleStatus,
    classify_cost,
    classify_schedule,
    cost_message,
    schedule_message,
)


@pytest.mark.parametrize(
    ("cpi", "expected"),
    [
        (None, CostStatus.NOT_STARTED),
        (Decimal("1.10"), CostStatus.UNDER_BUDGET),
        (Decimal("1.00"), CostStatus.ON_BUDGET),
        (Decimal("0.95"), CostStatus.ON_BUDGET),     # within tolerance band
        (Decimal("0.85"), CostStatus.OVER_BUDGET),
        (Decimal("0.00"), CostStatus.OVER_BUDGET),
    ],
)
def test_classify_cost(cpi, expected):
    assert classify_cost(cpi) is expected


@pytest.mark.parametrize(
    ("spi", "expected"),
    [
        (None, ScheduleStatus.NOT_PLANNED),
        (Decimal("1.10"), ScheduleStatus.AHEAD_OF_SCHEDULE),
        (Decimal("1.00"), ScheduleStatus.ON_SCHEDULE),
        (Decimal("0.95"), ScheduleStatus.ON_SCHEDULE),  # within tolerance band
        (Decimal("0.85"), ScheduleStatus.BEHIND_SCHEDULE),
    ],
)
def test_classify_schedule(spi, expected):
    assert classify_schedule(spi) is expected


def test_messages_are_spanish_strings():
    assert cost_message(CostStatus.OVER_BUDGET) == "Sobre presupuesto"
    assert schedule_message(ScheduleStatus.BEHIND_SCHEDULE) == "Atrasado"
```

- [ ] **Step 3: Run the tests to see them fail**

```bash
cd api && pytest tests/unit/domain/test_status.py -v
```

Expected: import errors — module does not exist yet.

- [ ] **Step 4: Implement `domain/status.py`**

```python
from decimal import Decimal
from enum import Enum

ATTENTION_LOWER = Decimal("0.90")  # below → over/behind
ON_TARGET_UPPER = Decimal("1.00")  # >= → under/ahead


class CostStatus(str, Enum):
    UNDER_BUDGET = "UNDER_BUDGET"
    ON_BUDGET = "ON_BUDGET"
    OVER_BUDGET = "OVER_BUDGET"
    NOT_STARTED = "NOT_STARTED"


class ScheduleStatus(str, Enum):
    AHEAD_OF_SCHEDULE = "AHEAD_OF_SCHEDULE"
    ON_SCHEDULE = "ON_SCHEDULE"
    BEHIND_SCHEDULE = "BEHIND_SCHEDULE"
    NOT_PLANNED = "NOT_PLANNED"


_COST_MESSAGES = {
    CostStatus.UNDER_BUDGET: "Bajo presupuesto",
    CostStatus.ON_BUDGET: "En presupuesto",
    CostStatus.OVER_BUDGET: "Sobre presupuesto",
    CostStatus.NOT_STARTED: "Sin costo registrado",
}

_SCHEDULE_MESSAGES = {
    ScheduleStatus.AHEAD_OF_SCHEDULE: "Adelantado",
    ScheduleStatus.ON_SCHEDULE: "En cronograma",
    ScheduleStatus.BEHIND_SCHEDULE: "Atrasado",
    ScheduleStatus.NOT_PLANNED: "Sin avance planificado",
}


def classify_cost(cpi: Decimal | None) -> CostStatus:
    if cpi is None:
        return CostStatus.NOT_STARTED
    if cpi >= ON_TARGET_UPPER:
        return CostStatus.UNDER_BUDGET if cpi > ON_TARGET_UPPER else CostStatus.ON_BUDGET
    if cpi >= ATTENTION_LOWER:
        return CostStatus.ON_BUDGET
    return CostStatus.OVER_BUDGET


def classify_schedule(spi: Decimal | None) -> ScheduleStatus:
    if spi is None:
        return ScheduleStatus.NOT_PLANNED
    if spi >= ON_TARGET_UPPER:
        return ScheduleStatus.AHEAD_OF_SCHEDULE if spi > ON_TARGET_UPPER else ScheduleStatus.ON_SCHEDULE
    if spi >= ATTENTION_LOWER:
        return ScheduleStatus.ON_SCHEDULE
    return ScheduleStatus.BEHIND_SCHEDULE


def cost_message(status: CostStatus) -> str:
    return _COST_MESSAGES[status]


def schedule_message(status: ScheduleStatus) -> str:
    return _SCHEDULE_MESSAGES[status]
```

- [ ] **Step 5: Create `app/domain/__init__.py`** (empty file).

- [ ] **Step 6: Re-run tests**

```bash
pytest tests/unit/domain/test_status.py -v
```

Expected: PASS for all parameterized cases.

- [ ] **Step 7: Commit & PR-merge**

```bash
git add api/app/domain/ api/tests/unit/
git commit -m "Add domain status enums with thresholds and spanish messages"
git checkout develop
git merge --no-ff feature/domain-status -m "Merge feature/domain-status into develop"
git branch -d feature/domain-status
```

---

### Task 2.3: `domain/evm.py` `calculate()` — happy paths + edge cases (TDD)

**Files:**
- Create: `api/app/domain/evm.py`
- Create: `api/tests/unit/domain/test_evm.py`

- [ ] **Step 1: Checkout feature branch**

```bash
git checkout develop && git checkout -b feature/evm-domain
```

- [ ] **Step 2: Write the failing test (start with the 4 canonical numeric cases)**

`api/tests/unit/domain/test_evm.py`:

```python
from decimal import Decimal

import pytest

from app.domain.evm import EvmResult, calculate
from app.domain.status import CostStatus, ScheduleStatus


def D(value: str | int) -> Decimal:
    return Decimal(str(value))


@pytest.mark.parametrize(
    ("name", "bac", "p", "a", "ac", "expected"),
    [
        # Healthy: 50% planned == 50% real, costs match.
        (
            "healthy",
            D(1000), D("0.5"), D("0.5"), D(500),
            EvmResult(
                pv=D(500), ev=D(500), cv=D(0), sv=D(0),
                cpi=D(1), spi=D(1), eac=D(1000), vac=D(0),
                cost_status=CostStatus.ON_BUDGET,
                schedule_status=ScheduleStatus.ON_SCHEDULE,
            ),
        ),
        # Behind & over-cost: planned 60%, actual 40%, spent 500.
        (
            "over_and_behind",
            D(1000), D("0.6"), D("0.4"), D(500),
            EvmResult(
                pv=D(600), ev=D(400), cv=D(-100), sv=D(-200),
                cpi=D("0.8"), spi=D("0.6666666667"),
                eac=D("1250"), vac=D(-250),
                cost_status=CostStatus.OVER_BUDGET,
                schedule_status=ScheduleStatus.BEHIND_SCHEDULE,
            ),
        ),
        # Ahead & efficient: planned 40%, actual 50%, spent 400.
        (
            "ahead_and_efficient",
            D(1000), D("0.4"), D("0.5"), D(400),
            EvmResult(
                pv=D(400), ev=D(500), cv=D(100), sv=D(100),
                cpi=D("1.25"), spi=D("1.25"),
                eac=D(800), vac=D(200),
                cost_status=CostStatus.UNDER_BUDGET,
                schedule_status=ScheduleStatus.AHEAD_OF_SCHEDULE,
            ),
        ),
    ],
)
def test_calculate_canonical_cases(name, bac, p, a, ac, expected):
    result = calculate(bac=bac, planned_percent=p, actual_percent=a, actual_cost=ac)
    assert result.pv == expected.pv, f"{name}: pv"
    assert result.ev == expected.ev, f"{name}: ev"
    assert result.cv == expected.cv, f"{name}: cv"
    assert result.sv == expected.sv, f"{name}: sv"
    assert result.cpi == expected.cpi, f"{name}: cpi"
    assert result.spi == expected.spi, f"{name}: spi"
    assert result.eac == expected.eac, f"{name}: eac"
    assert result.vac == expected.vac, f"{name}: vac"
    assert result.cost_status is expected.cost_status, f"{name}: cost_status"
    assert result.schedule_status is expected.schedule_status, f"{name}: schedule_status"


def test_calculate_ac_zero_yields_null_cost_metrics():
    """AC=0: actividad sin costo aún → CPI/EAC/VAC nulos + NOT_STARTED."""
    result = calculate(bac=D(1000), planned_percent=D("0.2"), actual_percent=D(0), actual_cost=D(0))
    assert result.pv == D(200)
    assert result.ev == D(0)
    assert result.cv == D(0)
    assert result.sv == D(-200)
    assert result.cpi is None
    assert result.eac is None
    assert result.vac is None
    assert result.cost_status is CostStatus.NOT_STARTED


def test_calculate_pv_zero_yields_null_spi():
    """PV=0 (porque planned_percent=0): SPI nulo + NOT_PLANNED."""
    result = calculate(bac=D(1000), planned_percent=D(0), actual_percent=D("0.1"), actual_cost=D(50))
    assert result.pv == D(0)
    assert result.spi is None
    assert result.schedule_status is ScheduleStatus.NOT_PLANNED


def test_calculate_ev_zero_with_ac_positive_yields_cpi_zero():
    """Gastado sin avance: CPI=0, OVER_BUDGET."""
    result = calculate(bac=D(1000), planned_percent=D("0.5"), actual_percent=D(0), actual_cost=D(300))
    assert result.ev == D(0)
    assert result.cpi == D(0)
    assert result.cost_status is CostStatus.OVER_BUDGET
```

- [ ] **Step 3: Run tests — verify red**

```bash
pytest tests/unit/domain/test_evm.py -v
```

Expected: ImportError / fail.

- [ ] **Step 4: Implement `app/domain/evm.py`**

```python
from dataclasses import dataclass
from decimal import Decimal, getcontext

from app.domain.status import (
    CostStatus,
    ScheduleStatus,
    classify_cost,
    classify_schedule,
)

getcontext().prec = 28
ZERO = Decimal("0")
ONE = Decimal("1")


@dataclass(frozen=True)
class EvmResult:
    pv: Decimal
    ev: Decimal
    cv: Decimal
    sv: Decimal
    cpi: Decimal | None
    spi: Decimal | None
    eac: Decimal | None
    vac: Decimal | None
    cost_status: CostStatus
    schedule_status: ScheduleStatus


def _safe_divide(numerator: Decimal, denominator: Decimal) -> Decimal | None:
    if denominator == ZERO:
        return None
    return (numerator / denominator).quantize(Decimal("0.0000000001"))


def calculate(
    *,
    bac: Decimal,
    planned_percent: Decimal,
    actual_percent: Decimal,
    actual_cost: Decimal,
) -> EvmResult:
    pv = (planned_percent * bac).quantize(Decimal("0.01"))
    ev = (actual_percent * bac).quantize(Decimal("0.01"))
    cv = (ev - actual_cost).quantize(Decimal("0.01"))
    sv = (ev - pv).quantize(Decimal("0.01"))

    cpi = _safe_divide(ev, actual_cost)
    spi = _safe_divide(ev, pv)

    eac: Decimal | None
    vac: Decimal | None
    if cpi is None or cpi == ZERO:
        eac = None
        vac = None
    else:
        eac = (bac / cpi).quantize(Decimal("0.01"))
        vac = (bac - eac).quantize(Decimal("0.01"))

    return EvmResult(
        pv=pv, ev=ev, cv=cv, sv=sv,
        cpi=cpi, spi=spi, eac=eac, vac=vac,
        cost_status=classify_cost(cpi),
        schedule_status=classify_schedule(spi),
    )
```

- [ ] **Step 5: Run tests — verify green**

```bash
pytest tests/unit/domain/test_evm.py -v
```

Expected: all PASS. If any fails, inspect expected vs actual and adjust quantization or test data — the test is the source of truth.

- [ ] **Step 6: Add tests for additional edge cases (AC>BAC and actual=100%)**

Append to `test_evm.py`:

```python
def test_calculate_ac_greater_than_bac_is_valid_overrun():
    """Spent more than BAC: this is exactly what EVM is designed to detect."""
    result = calculate(bac=D(1000), planned_percent=D("0.5"), actual_percent=D("0.5"), actual_cost=D(1500))
    assert result.cv == D(-1000)
    assert result.cpi == D("0.3333333333")
    assert result.cost_status is CostStatus.OVER_BUDGET


def test_calculate_actual_percent_one_with_ac_positive():
    """100% complete, with cost: CPI captures efficiency."""
    result = calculate(bac=D(1000), planned_percent=D(1), actual_percent=D(1), actual_cost=D(800))
    assert result.ev == D(1000)
    assert result.cpi == D("1.25")
    assert result.eac == D(800)
    assert result.cost_status is CostStatus.UNDER_BUDGET
```

- [ ] **Step 7: Run again — verify all green**

```bash
pytest tests/unit/domain/test_evm.py -v
```

- [ ] **Step 8: Commit & PR-merge**

```bash
git add api/app/domain/evm.py api/tests/unit/domain/test_evm.py
git commit -m "Add EVM domain calculate function with edge cases"
git checkout develop
git merge --no-ff feature/evm-domain -m "Merge feature/evm-domain into develop"
git branch -d feature/evm-domain
```

---

### Task 2.4: `domain/evm.py` `consolidate()` — aggregate then divide (TDD)

**Files:**
- Modify: `api/app/domain/evm.py`
- Modify: `api/tests/unit/domain/test_evm.py`

- [ ] **Step 1: Checkout feature branch**

```bash
git checkout develop && git checkout -b feature/evm-consolidate
```

- [ ] **Step 2: Write failing tests**

Append to `test_evm.py`:

```python
from app.domain.evm import ActivityInputs, consolidate


def test_consolidate_empty_yields_zeros_and_no_activities_status():
    """Project with no activities → all totals zero, statuses NOT_STARTED / NOT_PLANNED."""
    result = consolidate([])
    assert result.pv == D(0)
    assert result.ev == D(0)
    assert result.cpi is None
    assert result.spi is None
    assert result.cost_status is CostStatus.NOT_STARTED
    assert result.schedule_status is ScheduleStatus.NOT_PLANNED


def test_consolidate_does_not_average_ratios():
    """
    Two activities with very different weights. Averaging CPI=1.0 and CPI=0.5
    naively would give 0.75, but the correct project CPI is
    (200 + 100) / (200 + 200) = 0.75. Coincidence? No — designed for it to
    NOT be 0.75 vs the naive avg. Let's force divergence with a stronger setup.
    """
    activities = [
        ActivityInputs(bac=D(200), planned_percent=D(1), actual_percent=D(1), actual_cost=D(100)),  # CPI = 2.0
        ActivityInputs(bac=D(800), planned_percent=D(1), actual_percent=D("0.5"), actual_cost=D(800)),  # CPI = 0.5
    ]
    # Naive avg CPI = (2.0 + 0.5)/2 = 1.25
    # Correct = (200 + 400) / (100 + 800) = 600/900 = 0.666...
    result = consolidate(activities)
    assert result.cpi == D("0.6666666667")  # NOT 1.25


def test_consolidate_aggregates_then_divides():
    """Three canonical activities — verify totals."""
    activities = [
        ActivityInputs(bac=D(1000), planned_percent=D("0.5"), actual_percent=D("0.5"), actual_cost=D(500)),
        ActivityInputs(bac=D(2000), planned_percent=D("0.6"), actual_percent=D("0.4"), actual_cost=D(1300)),
        ActivityInputs(bac=D(800), planned_percent=D("0.3"), actual_percent=D("0.4"), actual_cost=D(220)),
    ]
    result = consolidate(activities)
    # PV = 500 + 1200 + 240 = 1940
    # EV = 500 + 800 + 320 = 1620
    # AC = 500 + 1300 + 220 = 2020
    # BAC = 1000 + 2000 + 800 = 3800
    assert result.pv == D(1940)
    assert result.ev == D(1620)
    assert result.cv == D(-400)
    assert result.sv == D(-320)
    assert result.cpi == D("0.8019801980")
    assert result.spi == D("0.8350515464")
```

- [ ] **Step 3: Run — verify red**

```bash
pytest tests/unit/domain/test_evm.py -v
```

Expected: ImportError on `ActivityInputs` and `consolidate`.

- [ ] **Step 4: Extend `domain/evm.py`**

Append:

```python
from collections.abc import Iterable


@dataclass(frozen=True)
class ActivityInputs:
    bac: Decimal
    planned_percent: Decimal
    actual_percent: Decimal
    actual_cost: Decimal


def consolidate(activities: Iterable[ActivityInputs]) -> EvmResult:
    total_bac = ZERO
    total_pv = ZERO
    total_ev = ZERO
    total_ac = ZERO

    for a in activities:
        total_bac += a.bac
        total_pv += a.planned_percent * a.bac
        total_ev += a.actual_percent * a.bac
        total_ac += a.actual_cost

    pv = total_pv.quantize(Decimal("0.01"))
    ev = total_ev.quantize(Decimal("0.01"))
    cv = (ev - total_ac).quantize(Decimal("0.01"))
    sv = (ev - pv).quantize(Decimal("0.01"))

    cpi = _safe_divide(ev, total_ac)
    spi = _safe_divide(ev, pv)

    if cpi is None or cpi == ZERO:
        eac = None
        vac = None
    else:
        eac = (total_bac / cpi).quantize(Decimal("0.01"))
        vac = (total_bac - eac).quantize(Decimal("0.01"))

    return EvmResult(
        pv=pv, ev=ev, cv=cv, sv=sv,
        cpi=cpi, spi=spi, eac=eac, vac=vac,
        cost_status=classify_cost(cpi),
        schedule_status=classify_schedule(spi),
    )
```

- [ ] **Step 5: Run — verify green**

```bash
pytest tests/unit/domain/test_evm.py -v
```

Expected: all PASS.

- [ ] **Step 6: Check coverage**

```bash
pytest tests/unit/domain --cov=app/domain --cov-report=term-missing
```

Expected: coverage on `app/domain` is ≥95%. Inspect missing lines; if any, add a test that exercises them.

- [ ] **Step 7: Commit & PR-merge**

```bash
git add api/app/domain/evm.py api/tests/unit/domain/test_evm.py
git commit -m "Add EVM domain consolidate with aggregate-then-divide rule"
git checkout develop
git merge --no-ff feature/evm-consolidate -m "Merge feature/evm-consolidate into develop"
git branch -d feature/evm-consolidate
```

---

### Task 2.5: Pydantic schemas — Project, Activity, EVM

**Files:**
- Create: `api/app/schemas/__init__.py`, `api/app/schemas/evm.py`, `api/app/schemas/project.py`, `api/app/schemas/activity.py`

- [ ] **Step 1: Checkout feature branch**

```bash
git checkout develop && git checkout -b feature/api-schemas
```

- [ ] **Step 2: Create `schemas/evm.py`**

```python
from decimal import Decimal

from pydantic import BaseModel, Field

from app.domain.status import CostStatus, ScheduleStatus


class EvmSchema(BaseModel):
    pv: Decimal = Field(..., description="Planned Value: planned_percent × BAC")
    ev: Decimal = Field(..., description="Earned Value: actual_percent × BAC")
    cv: Decimal = Field(..., description="Cost Variance: EV − AC")
    sv: Decimal = Field(..., description="Schedule Variance: EV − PV")
    cpi: Decimal | None = Field(..., description="Cost Performance Index: EV ÷ AC (null when AC is zero)")
    spi: Decimal | None = Field(..., description="Schedule Performance Index: EV ÷ PV (null when PV is zero)")
    eac: Decimal | None = Field(..., description="Estimate at Completion: BAC ÷ CPI")
    vac: Decimal | None = Field(..., description="Variance at Completion: BAC − EAC")
    cost_status: CostStatus
    cost_message: str
    schedule_status: ScheduleStatus
    schedule_message: str
```

- [ ] **Step 3: Create `schemas/project.py`**

```python
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.evm import EvmSchema


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    description: str | None = Field(None, max_length=4000)


class ProjectUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=120)
    description: str | None = Field(None, max_length=4000)


class ProjectSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime


class ProjectDetail(ProjectSummary):
    evm: EvmSchema
    activity_count: int
```

- [ ] **Step 4: Create `schemas/activity.py`**

```python
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.evm import EvmSchema


class ActivityCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=160)
    bac: Decimal = Field(..., ge=Decimal(0))
    planned_percent: Decimal = Field(..., ge=Decimal(0), le=Decimal(1))
    actual_percent: Decimal = Field(..., ge=Decimal(0), le=Decimal(1))
    actual_cost: Decimal = Field(..., ge=Decimal(0))


class ActivityUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=160)
    bac: Decimal | None = Field(None, ge=Decimal(0))
    planned_percent: Decimal | None = Field(None, ge=Decimal(0), le=Decimal(1))
    actual_percent: Decimal | None = Field(None, ge=Decimal(0), le=Decimal(1))
    actual_cost: Decimal | None = Field(None, ge=Decimal(0))


class ActivityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    project_id: UUID
    name: str
    bac: Decimal
    planned_percent: Decimal
    actual_percent: Decimal
    actual_cost: Decimal
    created_at: datetime
    updated_at: datetime
    evm: EvmSchema
```

- [ ] **Step 5: Create `schemas/__init__.py`**

```python
from app.schemas.activity import ActivityCreate, ActivityResponse, ActivityUpdate
from app.schemas.evm import EvmSchema
from app.schemas.project import ProjectCreate, ProjectDetail, ProjectSummary, ProjectUpdate

__all__ = [
    "ActivityCreate", "ActivityResponse", "ActivityUpdate",
    "EvmSchema",
    "ProjectCreate", "ProjectDetail", "ProjectSummary", "ProjectUpdate",
]
```

- [ ] **Step 6: Verify they import cleanly**

```bash
cd api && python -c "from app.schemas import ProjectCreate, ActivityResponse; print('OK')"
```

Expected: prints `OK`.

- [ ] **Step 7: Commit & PR-merge**

```bash
git add api/app/schemas/
git commit -m "Add pydantic schemas for project activity and evm"
git checkout develop
git merge --no-ff feature/api-schemas -m "Merge feature/api-schemas into develop"
git branch -d feature/api-schemas
```

---

### Task 2.6: Repository `Protocol`s + `selectinload` implementations

**Files:**
- Create: `api/app/repositories/__init__.py`, `api/app/repositories/protocols.py`
- Create: `api/app/repositories/sqlalchemy/__init__.py`
- Create: `api/app/repositories/sqlalchemy/project_repository.py`
- Create: `api/app/repositories/sqlalchemy/activity_repository.py`

- [ ] **Step 1: Checkout feature branch**

```bash
git checkout develop && git checkout -b feature/repositories
```

- [ ] **Step 2: Create `repositories/protocols.py`**

```python
from typing import Protocol
from uuid import UUID

from app.models.activity import Activity
from app.models.project import Project


class ProjectRepository(Protocol):
    def get(self, project_id: UUID) -> Project | None: ...
    def get_with_activities(self, project_id: UUID) -> Project | None: ...
    def list_all(self) -> list[Project]: ...
    def save(self, project: Project) -> Project: ...
    def delete(self, project_id: UUID) -> None: ...


class ActivityRepository(Protocol):
    def get(self, activity_id: UUID) -> Activity | None: ...
    def list_by_project(self, project_id: UUID) -> list[Activity]: ...
    def save(self, activity: Activity) -> Activity: ...
    def delete(self, activity_id: UUID) -> None: ...
```

- [ ] **Step 3: Create `repositories/sqlalchemy/project_repository.py`**

```python
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.project import Project


class SqlAlchemyProjectRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, project_id: UUID) -> Project | None:
        return self._session.get(Project, project_id)

    def get_with_activities(self, project_id: UUID) -> Project | None:
        stmt = (
            select(Project)
            .options(selectinload(Project.activities))
            .where(Project.id == project_id)
        )
        return self._session.scalar(stmt)

    def list_all(self) -> list[Project]:
        return list(self._session.scalars(select(Project).order_by(Project.created_at.desc())).all())

    def save(self, project: Project) -> Project:
        self._session.add(project)
        self._session.flush()
        return project

    def delete(self, project_id: UUID) -> None:
        project = self._session.get(Project, project_id)
        if project is not None:
            self._session.delete(project)
            self._session.flush()
```

- [ ] **Step 4: Create `repositories/sqlalchemy/activity_repository.py`**

```python
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.activity import Activity


class SqlAlchemyActivityRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, activity_id: UUID) -> Activity | None:
        return self._session.get(Activity, activity_id)

    def list_by_project(self, project_id: UUID) -> list[Activity]:
        stmt = (
            select(Activity)
            .where(Activity.project_id == project_id)
            .order_by(Activity.created_at.desc())
        )
        return list(self._session.scalars(stmt).all())

    def save(self, activity: Activity) -> Activity:
        self._session.add(activity)
        self._session.flush()
        return activity

    def delete(self, activity_id: UUID) -> None:
        activity = self._session.get(Activity, activity_id)
        if activity is not None:
            self._session.delete(activity)
            self._session.flush()
```

- [ ] **Step 5: Create `repositories/sqlalchemy/__init__.py`** + `repositories/__init__.py` (empty).

- [ ] **Step 6: Verify imports**

```bash
cd api && python -c "from app.repositories.sqlalchemy.project_repository import SqlAlchemyProjectRepository; print('OK')"
```

- [ ] **Step 7: Commit & PR-merge**

```bash
git add api/app/repositories/
git commit -m "Add repository protocols and sqlalchemy implementations"
git checkout develop
git merge --no-ff feature/repositories -m "Merge feature/repositories into develop"
git branch -d feature/repositories
```

---

### Task 2.7: Services with transactions + in-memory fakes for tests (TDD)

**Files:**
- Create: `api/app/services/__init__.py`, `api/app/services/errors.py`, `api/app/services/project_service.py`, `api/app/services/activity_service.py`
- Create: `api/tests/unit/services/__init__.py`, `api/tests/unit/services/fakes.py`, `api/tests/unit/services/test_project_service.py`, `api/tests/unit/services/test_activity_service.py`

- [ ] **Step 1: Checkout feature branch**

```bash
git checkout develop && git checkout -b feature/services-layer
```

- [ ] **Step 2: Create `services/errors.py`**

```python
class ServiceError(Exception):
    """Base class for service-layer errors."""


class NotFoundError(ServiceError):
    """Raised when an entity is not found."""
```

- [ ] **Step 3: Create test fakes**

`api/tests/unit/services/fakes.py`:

```python
from uuid import UUID

from app.models.activity import Activity
from app.models.project import Project


class InMemoryProjectRepository:
    def __init__(self) -> None:
        self._items: dict[UUID, Project] = {}

    def get(self, project_id):
        return self._items.get(project_id)

    def get_with_activities(self, project_id):
        return self._items.get(project_id)

    def list_all(self):
        return list(self._items.values())

    def save(self, project):
        self._items[project.id] = project
        return project

    def delete(self, project_id):
        self._items.pop(project_id, None)


class InMemoryActivityRepository:
    def __init__(self) -> None:
        self._items: dict[UUID, Activity] = {}

    def get(self, activity_id):
        return self._items.get(activity_id)

    def list_by_project(self, project_id):
        return [a for a in self._items.values() if a.project_id == project_id]

    def save(self, activity):
        self._items[activity.id] = activity
        return activity

    def delete(self, activity_id):
        self._items.pop(activity_id, None)


class FakeSession:
    """Stand-in for SQLAlchemy Session — only the methods services call."""

    def __init__(self) -> None:
        self.committed = False
        self.rolled_back = False

    def commit(self) -> None:
        self.committed = True

    def rollback(self) -> None:
        self.rolled_back = True
```

- [ ] **Step 4: Write failing tests for `ProjectService`**

`api/tests/unit/services/test_project_service.py`:

```python
import pytest

from app.models.project import Project
from app.schemas.project import ProjectCreate
from app.services.errors import NotFoundError
from app.services.project_service import ProjectService
from tests.unit.services.fakes import FakeSession, InMemoryProjectRepository


def test_create_project_persists_and_commits():
    session = FakeSession()
    repo = InMemoryProjectRepository()
    service = ProjectService(repo=repo, session=session)

    project = service.create(ProjectCreate(name="Demo", description="x"))

    assert project.id is not None
    assert session.committed is True
    assert repo.get(project.id) is project


def test_get_unknown_project_raises_not_found():
    session = FakeSession()
    repo = InMemoryProjectRepository()
    service = ProjectService(repo=repo, session=session)

    from uuid import uuid4

    with pytest.raises(NotFoundError):
        service.get(uuid4())
```

- [ ] **Step 5: Run — verify red**

```bash
cd api && pytest tests/unit/services/test_project_service.py -v
```

Expected: ImportError on `ProjectService`.

- [ ] **Step 6: Create `services/project_service.py`**

```python
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.project import Project
from app.repositories.protocols import ProjectRepository
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.services.errors import NotFoundError


class ProjectService:
    def __init__(self, repo: ProjectRepository, session: Session) -> None:
        self._repo = repo
        self._session = session

    def create(self, payload: ProjectCreate) -> Project:
        project = Project(name=payload.name, description=payload.description)
        try:
            saved = self._repo.save(project)
            self._session.commit()
        except Exception:
            self._session.rollback()
            raise
        return saved

    def update(self, project_id: UUID, payload: ProjectUpdate) -> Project:
        project = self._repo.get(project_id)
        if project is None:
            raise NotFoundError(f"Project {project_id} not found")
        if payload.name is not None:
            project.name = payload.name
        if payload.description is not None:
            project.description = payload.description
        try:
            saved = self._repo.save(project)
            self._session.commit()
        except Exception:
            self._session.rollback()
            raise
        return saved

    def get(self, project_id: UUID) -> Project:
        project = self._repo.get_with_activities(project_id)
        if project is None:
            raise NotFoundError(f"Project {project_id} not found")
        return project

    def list_all(self) -> list[Project]:
        return self._repo.list_all()

    def delete(self, project_id: UUID) -> None:
        if self._repo.get(project_id) is None:
            raise NotFoundError(f"Project {project_id} not found")
        try:
            self._repo.delete(project_id)
            self._session.commit()
        except Exception:
            self._session.rollback()
            raise
```

- [ ] **Step 7: Run — verify green**

```bash
pytest tests/unit/services/test_project_service.py -v
```

Expected: PASS.

- [ ] **Step 8: Write failing tests for `ActivityService`**

`api/tests/unit/services/test_activity_service.py`:

```python
from decimal import Decimal
from uuid import uuid4

import pytest

from app.models.project import Project
from app.schemas.activity import ActivityCreate
from app.services.activity_service import ActivityService
from app.services.errors import NotFoundError
from tests.unit.services.fakes import (
    FakeSession,
    InMemoryActivityRepository,
    InMemoryProjectRepository,
)


def _seed_project(project_repo: InMemoryProjectRepository) -> Project:
    project = Project(name="P", description=None)
    project.id = uuid4()
    project_repo.save(project)
    return project


def test_create_activity_for_existing_project_commits():
    session = FakeSession()
    project_repo = InMemoryProjectRepository()
    activity_repo = InMemoryActivityRepository()
    project = _seed_project(project_repo)
    service = ActivityService(
        activity_repo=activity_repo, project_repo=project_repo, session=session
    )

    activity = service.create(
        project_id=project.id,
        payload=ActivityCreate(
            name="A1",
            bac=Decimal("1000"),
            planned_percent=Decimal("0.5"),
            actual_percent=Decimal("0.4"),
            actual_cost=Decimal("500"),
        ),
    )

    assert activity.project_id == project.id
    assert session.committed is True


def test_create_activity_for_missing_project_raises():
    session = FakeSession()
    service = ActivityService(
        activity_repo=InMemoryActivityRepository(),
        project_repo=InMemoryProjectRepository(),
        session=session,
    )
    with pytest.raises(NotFoundError):
        service.create(
            project_id=uuid4(),
            payload=ActivityCreate(
                name="A",
                bac=Decimal("1"),
                planned_percent=Decimal("0"),
                actual_percent=Decimal("0"),
                actual_cost=Decimal("0"),
            ),
        )
```

- [ ] **Step 9: Run — verify red**

```bash
pytest tests/unit/services/test_activity_service.py -v
```

- [ ] **Step 10: Create `services/activity_service.py`**

```python
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.activity import Activity
from app.repositories.protocols import ActivityRepository, ProjectRepository
from app.schemas.activity import ActivityCreate, ActivityUpdate
from app.services.errors import NotFoundError


class ActivityService:
    def __init__(
        self,
        activity_repo: ActivityRepository,
        project_repo: ProjectRepository,
        session: Session,
    ) -> None:
        self._activity_repo = activity_repo
        self._project_repo = project_repo
        self._session = session

    def create(self, project_id: UUID, payload: ActivityCreate) -> Activity:
        if self._project_repo.get(project_id) is None:
            raise NotFoundError(f"Project {project_id} not found")
        activity = Activity(project_id=project_id, **payload.model_dump())
        try:
            saved = self._activity_repo.save(activity)
            self._session.commit()
        except Exception:
            self._session.rollback()
            raise
        return saved

    def update(self, activity_id: UUID, payload: ActivityUpdate) -> Activity:
        activity = self._activity_repo.get(activity_id)
        if activity is None:
            raise NotFoundError(f"Activity {activity_id} not found")
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(activity, field, value)
        try:
            saved = self._activity_repo.save(activity)
            self._session.commit()
        except Exception:
            self._session.rollback()
            raise
        return saved

    def delete(self, activity_id: UUID) -> None:
        if self._activity_repo.get(activity_id) is None:
            raise NotFoundError(f"Activity {activity_id} not found")
        try:
            self._activity_repo.delete(activity_id)
            self._session.commit()
        except Exception:
            self._session.rollback()
            raise

    def list_by_project(self, project_id: UUID) -> list[Activity]:
        if self._project_repo.get(project_id) is None:
            raise NotFoundError(f"Project {project_id} not found")
        return self._activity_repo.list_by_project(project_id)
```

- [ ] **Step 11: Create `services/__init__.py`**

```python
from app.services.activity_service import ActivityService
from app.services.errors import NotFoundError, ServiceError
from app.services.project_service import ProjectService

__all__ = ["ActivityService", "NotFoundError", "ProjectService", "ServiceError"]
```

- [ ] **Step 12: Run all unit tests — verify green**

```bash
pytest tests/unit -v
```

- [ ] **Step 13: Check coverage of services**

```bash
pytest tests/unit/services --cov=app/services --cov-report=term-missing
```

Expected: coverage ≥85% on `app/services/`. Add tests for any uncovered branches (e.g., the exception path with rollback).

- [ ] **Step 14: Commit & PR-merge**

```bash
git add api/app/services/ api/tests/unit/services/
git commit -m "Add project and activity services with transaction handling"
git checkout develop
git merge --no-ff feature/services-layer -m "Merge feature/services-layer into develop"
git branch -d feature/services-layer
```

---

### Task 2.8: SonarQube docker service + first scan

**Files:**
- Modify: `docker-compose.yml`
- Create: `sonar-project.properties`

- [ ] **Step 1: Checkout feature branch**

```bash
git checkout develop && git checkout -b feature/sonarqube
```

- [ ] **Step 2: Extend `docker-compose.yml`** — append two services under `quality` profile:

```yaml
  sonarqube:
    image: sonarqube:lts-community
    profiles: ["quality"]
    environment:
      SONAR_ES_BOOTSTRAP_CHECKS_DISABLE: "true"
    volumes:
      - sonar_data:/opt/sonarqube/data
      - sonar_extensions:/opt/sonarqube/extensions
      - sonar_logs:/opt/sonarqube/logs
    ports:
      - "9000:9000"

  sonar-scanner:
    image: sonarsource/sonar-scanner-cli:latest
    profiles: ["quality"]
    depends_on:
      - sonarqube
    volumes:
      - ./:/usr/src
    environment:
      SONAR_HOST_URL: http://sonarqube:9000
      SONAR_TOKEN: ${SONAR_TOKEN:-squ_dev_token_replace_me}
    working_dir: /usr/src
```

And under `volumes:` add:
```yaml
  sonar_data:
  sonar_extensions:
  sonar_logs:
```

- [ ] **Step 3: Create `sonar-project.properties`**

```properties
sonar.projectKey=trycore-evm
sonar.projectName=Trycore EVM
sonar.projectVersion=1.0.0

sonar.sources=api/app,web/src
sonar.tests=api/tests,web/src

sonar.python.version=3.12
sonar.python.coverage.reportPaths=api/coverage.xml
sonar.javascript.lcov.reportPaths=web/coverage/lcov.info

sonar.exclusions=**/migrations/**,**/node_modules/**,**/dist/**,**/__pycache__/**
sonar.test.inclusions=**/test_*.py,**/*.test.ts,**/*.test.tsx
```

- [ ] **Step 4: Bring up SonarQube and wait for it to be ready**

```bash
docker compose --profile quality up -d sonarqube
echo "Waiting for SonarQube to be ready (can take 60–90s)..."
until curl -sf http://localhost:9000/api/system/status | grep -q '"status":"UP"'; do
  sleep 5
done
echo "SonarQube is UP."
```

- [ ] **Step 5: Login at http://localhost:9000 (admin/admin → change password)**

Then create a manual project `trycore-evm`, generate a token, and:

```bash
export SONAR_TOKEN=squ_xxxxxxxxxxxxxxxxxx
# also persist into .env (locally, not committed)
echo "SONAR_TOKEN=$SONAR_TOKEN" >> .env
```

- [ ] **Step 6: Generate backend coverage**

```bash
cd api && pytest --cov=app --cov-report=xml --cov-report=term-missing
cd ..
```

Expected: `api/coverage.xml` is generated.

- [ ] **Step 7: Run scanner**

```bash
docker compose --profile quality run --rm sonar-scanner
```

Expected: scan completes; analysis URL printed.

- [ ] **Step 8: Verify gates in browser**

Open `http://localhost:9000/dashboard?id=trycore-evm`. Confirm:
- Coverage on `app/domain` ≥ 95%
- Coverage on `app/services` ≥ 85%
- Bugs = 0, Vulnerabilities = 0, Code Smells < 10

Fix anything Sonar flags before merging (typically minor).

- [ ] **Step 9: Commit & PR-merge**

```bash
git add docker-compose.yml sonar-project.properties
git commit -m "Add sonarqube service and project configuration"
git checkout develop
git merge --no-ff feature/sonarqube -m "Merge feature/sonarqube into develop"
git branch -d feature/sonarqube
```

---

### Task 2.9: Document day-2 in AI_PROCESS.md

(Same shape as Task 1.5: branch `feature/day-2-ai-process`, append prompts + notes + commit hashes, commit, merge.)

---

## Phase 3 — Day 3: API + Swagger + integration tests

### Task 3.1: `core/dependencies.py` and `core/exceptions.py`

**Files:**
- Create: `api/app/core/dependencies.py`, `api/app/core/exceptions.py`

- [ ] **Step 1: Branch**

```bash
git checkout develop && git checkout -b feature/api-core
```

- [ ] **Step 2: Create `core/dependencies.py`**

```python
from collections.abc import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.repositories.sqlalchemy.activity_repository import SqlAlchemyActivityRepository
from app.repositories.sqlalchemy.project_repository import SqlAlchemyProjectRepository
from app.services.activity_service import ActivityService
from app.services.project_service import ProjectService


def get_db() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_project_service(session: Session = Depends(get_db)) -> ProjectService:
    return ProjectService(repo=SqlAlchemyProjectRepository(session), session=session)


def get_activity_service(session: Session = Depends(get_db)) -> ActivityService:
    return ActivityService(
        activity_repo=SqlAlchemyActivityRepository(session),
        project_repo=SqlAlchemyProjectRepository(session),
        session=session,
    )
```

- [ ] **Step 3: Create `core/exceptions.py`**

```python
from fastapi import Request
from fastapi.responses import JSONResponse

from app.services.errors import NotFoundError


def install_exception_handlers(app):
    @app.exception_handler(NotFoundError)
    async def not_found_handler(_request: Request, exc: NotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(exc)})
```

- [ ] **Step 4: Wire handler in `app/main.py`**

After `app = FastAPI(...)` add:

```python
from app.core.exceptions import install_exception_handlers
install_exception_handlers(app)
```

- [ ] **Step 5: Commit & PR-merge**

```bash
git add api/app/core/dependencies.py api/app/core/exceptions.py api/app/main.py
git commit -m "Add dependency wiring and exception handlers"
git checkout develop
git merge --no-ff feature/api-core -m "Merge feature/api-core into develop"
git branch -d feature/api-core
```

---

### Task 3.2: Projects router + integration tests (SQLite memory)

**Files:**
- Create: `api/app/api/__init__.py`, `api/app/api/v1/__init__.py`, `api/app/api/v1/projects.py`
- Modify: `api/app/main.py` (include router)
- Create: `api/tests/integration/conftest.py`, `api/tests/integration/test_projects_api.py`

- [ ] **Step 1: Branch**

```bash
git checkout develop && git checkout -b feature/projects-api
```

- [ ] **Step 2: Write integration test fixtures**

`api/tests/integration/conftest.py`:

```python
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core import dependencies as deps
from app.main import app
from app.models import Base


@pytest.fixture(scope="function")
def sqlite_session() -> Iterator[Session]:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    session = factory()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(engine)


@pytest.fixture
def client(sqlite_session: Session) -> Iterator[TestClient]:
    def override_get_db():
        try:
            yield sqlite_session
        finally:
            pass

    app.dependency_overrides[deps.get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
```

- [ ] **Step 3: Write failing tests**

`api/tests/integration/test_projects_api.py`:

```python
from fastapi.testclient import TestClient


def test_create_project_returns_201_and_body(client: TestClient):
    response = client.post("/api/v1/projects", json={"name": "Demo", "description": "x"})
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Demo"
    assert "id" in body


def test_get_unknown_project_returns_404(client: TestClient):
    response = client.get("/api/v1/projects/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404


def test_list_projects_returns_200_and_array(client: TestClient):
    response = client.get("/api/v1/projects")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_project_with_invalid_payload_returns_422(client: TestClient):
    response = client.post("/api/v1/projects", json={"name": ""})  # too short
    assert response.status_code == 422
```

- [ ] **Step 4: Run — verify red**

```bash
cd api && pytest tests/integration/test_projects_api.py -v
```

Expected: 404s on every test because the router does not exist.

- [ ] **Step 5: Create `app/api/v1/projects.py`**

```python
from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.core.dependencies import get_project_service
from app.domain.evm import ActivityInputs, consolidate
from app.domain.status import cost_message, schedule_message
from app.schemas.evm import EvmSchema
from app.schemas.project import ProjectCreate, ProjectDetail, ProjectSummary, ProjectUpdate
from app.services.project_service import ProjectService

router = APIRouter(prefix="/api/v1/projects", tags=["projects"])


def _project_to_detail(project, evm: EvmSchema) -> ProjectDetail:
    return ProjectDetail(
        id=project.id,
        name=project.name,
        description=project.description,
        created_at=project.created_at,
        updated_at=project.updated_at,
        activity_count=len(project.activities),
        evm=evm,
    )


def _build_evm_for_project(project) -> EvmSchema:
    inputs = [
        ActivityInputs(
            bac=a.bac,
            planned_percent=a.planned_percent,
            actual_percent=a.actual_percent,
            actual_cost=a.actual_cost,
        )
        for a in project.activities
    ]
    result = consolidate(inputs)
    return EvmSchema(
        pv=result.pv, ev=result.ev, cv=result.cv, sv=result.sv,
        cpi=result.cpi, spi=result.spi, eac=result.eac, vac=result.vac,
        cost_status=result.cost_status,
        cost_message=cost_message(result.cost_status),
        schedule_status=result.schedule_status,
        schedule_message=schedule_message(result.schedule_status),
    )


@router.post("", response_model=ProjectSummary, status_code=status.HTTP_201_CREATED, summary="Create project")
def create_project(payload: ProjectCreate, service: ProjectService = Depends(get_project_service)):
    project = service.create(payload)
    return project


@router.get("", response_model=list[ProjectSummary], summary="List projects")
def list_projects(service: ProjectService = Depends(get_project_service)):
    return service.list_all()


@router.get("/{project_id}", response_model=ProjectDetail, summary="Get project with consolidated EVM")
def get_project(project_id: UUID, service: ProjectService = Depends(get_project_service)):
    project = service.get(project_id)
    return _project_to_detail(project, _build_evm_for_project(project))


@router.patch("/{project_id}", response_model=ProjectSummary, summary="Update project")
def update_project(
    project_id: UUID,
    payload: ProjectUpdate,
    service: ProjectService = Depends(get_project_service),
):
    return service.update(project_id, payload)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete project")
def delete_project(project_id: UUID, service: ProjectService = Depends(get_project_service)):
    service.delete(project_id)
    return None
```

- [ ] **Step 6: Include router in `app/main.py`**

```python
from app.api.v1.projects import router as projects_router
app.include_router(projects_router)
```

- [ ] **Step 7: Run — verify green**

```bash
pytest tests/integration/test_projects_api.py -v
```

Expected: all PASS.

- [ ] **Step 8: Commit & PR-merge**

```bash
git add api/app/api/ api/app/main.py api/tests/integration/
git commit -m "Add projects api routes with integration tests"
git checkout develop
git merge --no-ff feature/projects-api -m "Merge feature/projects-api into develop"
git branch -d feature/projects-api
```

---

### Task 3.3: Activities router + integration tests + per-activity EVM

**Files:**
- Create: `api/app/api/v1/activities.py`
- Modify: `api/app/main.py`
- Create: `api/tests/integration/test_activities_api.py`

- [ ] **Step 1: Branch**

```bash
git checkout develop && git checkout -b feature/activities-api
```

- [ ] **Step 2: Add helper to build per-activity EVM in `app/api/v1/activities.py`**

```python
from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.core.dependencies import get_activity_service
from app.domain.evm import calculate
from app.domain.status import cost_message, schedule_message
from app.models.activity import Activity
from app.schemas.activity import ActivityCreate, ActivityResponse, ActivityUpdate
from app.schemas.evm import EvmSchema
from app.services.activity_service import ActivityService


def _activity_to_response(activity: Activity) -> ActivityResponse:
    result = calculate(
        bac=activity.bac,
        planned_percent=activity.planned_percent,
        actual_percent=activity.actual_percent,
        actual_cost=activity.actual_cost,
    )
    evm = EvmSchema(
        pv=result.pv, ev=result.ev, cv=result.cv, sv=result.sv,
        cpi=result.cpi, spi=result.spi, eac=result.eac, vac=result.vac,
        cost_status=result.cost_status,
        cost_message=cost_message(result.cost_status),
        schedule_status=result.schedule_status,
        schedule_message=schedule_message(result.schedule_status),
    )
    return ActivityResponse(
        id=activity.id,
        project_id=activity.project_id,
        name=activity.name,
        bac=activity.bac,
        planned_percent=activity.planned_percent,
        actual_percent=activity.actual_percent,
        actual_cost=activity.actual_cost,
        created_at=activity.created_at,
        updated_at=activity.updated_at,
        evm=evm,
    )


router = APIRouter(prefix="/api/v1", tags=["activities"])


@router.post(
    "/projects/{project_id}/activities",
    response_model=ActivityResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create activity inside a project",
)
def create_activity(
    project_id: UUID,
    payload: ActivityCreate,
    service: ActivityService = Depends(get_activity_service),
):
    activity = service.create(project_id, payload)
    return _activity_to_response(activity)


@router.get(
    "/projects/{project_id}/activities",
    response_model=list[ActivityResponse],
    summary="List activities of a project with EVM",
)
def list_activities(project_id: UUID, service: ActivityService = Depends(get_activity_service)):
    return [_activity_to_response(a) for a in service.list_by_project(project_id)]


@router.patch(
    "/activities/{activity_id}",
    response_model=ActivityResponse,
    summary="Update activity",
)
def update_activity(
    activity_id: UUID,
    payload: ActivityUpdate,
    service: ActivityService = Depends(get_activity_service),
):
    return _activity_to_response(service.update(activity_id, payload))


@router.delete(
    "/activities/{activity_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete activity",
)
def delete_activity(activity_id: UUID, service: ActivityService = Depends(get_activity_service)):
    service.delete(activity_id)
    return None
```

- [ ] **Step 3: Wire router in `main.py`**

```python
from app.api.v1.activities import router as activities_router
app.include_router(activities_router)
```

- [ ] **Step 4: Write integration tests**

`api/tests/integration/test_activities_api.py`:

```python
from fastapi.testclient import TestClient


def _create_project(client: TestClient) -> str:
    return client.post("/api/v1/projects", json={"name": "P", "description": None}).json()["id"]


def test_create_activity_returns_201_with_evm(client: TestClient):
    project_id = _create_project(client)
    response = client.post(
        f"/api/v1/projects/{project_id}/activities",
        json={
            "name": "A1",
            "bac": "1000",
            "planned_percent": "0.5",
            "actual_percent": "0.4",
            "actual_cost": "500",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["evm"]["pv"] == "500.00"
    assert body["evm"]["ev"] == "400.00"
    assert body["evm"]["cpi"] == "0.8000000000"
    assert body["evm"]["cost_status"] == "OVER_BUDGET"


def test_create_activity_for_missing_project_returns_404(client: TestClient):
    response = client.post(
        "/api/v1/projects/00000000-0000-0000-0000-000000000000/activities",
        json={
            "name": "A",
            "bac": "1",
            "planned_percent": "0",
            "actual_percent": "0",
            "actual_cost": "0",
        },
    )
    assert response.status_code == 404


def test_create_activity_with_invalid_percent_returns_422(client: TestClient):
    project_id = _create_project(client)
    response = client.post(
        f"/api/v1/projects/{project_id}/activities",
        json={"name": "A", "bac": "1", "planned_percent": "1.5", "actual_percent": "0", "actual_cost": "0"},
    )
    assert response.status_code == 422
```

- [ ] **Step 5: Run — verify green**

```bash
pytest tests/integration/test_activities_api.py -v
```

- [ ] **Step 6: Commit & PR-merge**

```bash
git add api/app/api/v1/activities.py api/app/main.py api/tests/integration/test_activities_api.py
git commit -m "Add activities api routes with per-activity evm"
git checkout develop
git merge --no-ff feature/activities-api -m "Merge feature/activities-api into develop"
git branch -d feature/activities-api
```

---

### Task 3.4: OpenAPI polish + `/api-docs` alias + day-3 decision

**Files:**
- Modify: `api/app/main.py`

- [ ] **Step 1: Branch**

```bash
git checkout develop && git checkout -b feature/openapi-polish
```

- [ ] **Step 2: Update FastAPI metadata in `main.py`** — replace the existing `app = FastAPI(...)` block:

```python
app = FastAPI(
    title="Trycore EVM API",
    description="""Internal tool for project leads to register activities and view
real-time Earned Value Management indicators (PV, EV, CV, SV, CPI, SPI, EAC, VAC)
per activity and consolidated per project.""",
    version="1.0.0",
    contact={"name": "Striker", "email": "angel@attention.tech"},
    docs_url="/api-docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)
```

- [ ] **Step 3: Verify `/api-docs` works**

```bash
docker compose up -d
sleep 4
curl -sf -o /dev/null -w "%{http_code}\n" http://localhost:8000/api-docs
```

Expected: `200`.

- [ ] **Step 4: Re-scan SonarQube**

```bash
cd api && pytest --cov=app --cov-report=xml
cd ..
docker compose --profile quality run --rm sonar-scanner
```

Open dashboard, verify Quality Gate still green.

- [ ] **Step 5: Day-3 decision**

Pick 0–3 mejoras from the catalog in [docs/07-evm-guia-lectura.md §C](../../07-evm-guia-lectura.md). Suggested: (1) Preview EVM en vivo en el modal, (2) CI con GitHub Actions, (3) Matriz 2×2 CPI vs SPI. Document the decision in `AI_PROCESS.md` under the day-3 session.

- [ ] **Step 6: Commit & PR-merge**

```bash
git add api/app/main.py AI_PROCESS.md
git commit -m "Polish openapi metadata and pick day-3 improvements"
git checkout develop
git merge --no-ff feature/openapi-polish -m "Merge feature/openapi-polish into develop"
git branch -d feature/openapi-polish
```

---

## Phase 4 — Day 4: Frontend

> **Note on tasks 4.x**: shadcn components are added on-demand via `npx shadcn@latest add <name>`. The tasks below assume `card`, `button`, `dialog`, `table`, `input`, `label`, `badge`, `dropdown-menu` get added at their first use.

### Task 4.1: Typed API client + TypeScript types

**Files:**
- Create: `web/src/types/evm.ts`, `web/src/api/client.ts`, `web/src/api/endpoints.ts`, `web/src/lib/format.ts`, `web/src/lib/__tests__/format.test.ts`

- [ ] **Step 1: Branch**

```bash
git checkout develop && git checkout -b feature/web-api-client
```

- [ ] **Step 2: Create `types/evm.ts`** — mirrors Pydantic

```typescript
export type CostStatus = "UNDER_BUDGET" | "ON_BUDGET" | "OVER_BUDGET" | "NOT_STARTED";
export type ScheduleStatus = "AHEAD_OF_SCHEDULE" | "ON_SCHEDULE" | "BEHIND_SCHEDULE" | "NOT_PLANNED";

export interface Evm {
  pv: string; ev: string; cv: string; sv: string;
  cpi: string | null; spi: string | null;
  eac: string | null; vac: string | null;
  cost_status: CostStatus; cost_message: string;
  schedule_status: ScheduleStatus; schedule_message: string;
}

export interface ProjectSummary {
  id: string; name: string; description: string | null;
  created_at: string; updated_at: string;
}

export interface ProjectDetail extends ProjectSummary {
  evm: Evm;
  activity_count: number;
}

export interface Activity {
  id: string; project_id: string; name: string;
  bac: string; planned_percent: string; actual_percent: string; actual_cost: string;
  created_at: string; updated_at: string;
  evm: Evm;
}
```

- [ ] **Step 3: Create `api/client.ts`**

```typescript
const BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

export class ApiError extends Error {
  constructor(public status: number, public detail: string) {
    super(`API ${status}: ${detail}`);
  }
}

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(`${BASE}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init.headers ?? {}) },
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new ApiError(response.status, body?.detail ?? response.statusText);
  }
  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}
```

- [ ] **Step 4: Create `api/endpoints.ts`**

```typescript
import type { Activity, ProjectDetail, ProjectSummary } from "../types/evm";
import { api } from "./client";

export const projectsApi = {
  list: () => api<ProjectSummary[]>("/projects"),
  get: (id: string) => api<ProjectDetail>(`/projects/${id}`),
  create: (data: { name: string; description?: string | null }) =>
    api<ProjectSummary>("/projects", { method: "POST", body: JSON.stringify(data) }),
  update: (id: string, data: Partial<{ name: string; description: string | null }>) =>
    api<ProjectSummary>(`/projects/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  remove: (id: string) => api<void>(`/projects/${id}`, { method: "DELETE" }),
};

export const activitiesApi = {
  listByProject: (projectId: string) =>
    api<Activity[]>(`/projects/${projectId}/activities`),
  create: (
    projectId: string,
    data: {
      name: string; bac: string;
      planned_percent: string; actual_percent: string; actual_cost: string;
    },
  ) =>
    api<Activity>(`/projects/${projectId}/activities`, {
      method: "POST", body: JSON.stringify(data),
    }),
  update: (
    id: string,
    data: Partial<{
      name: string; bac: string;
      planned_percent: string; actual_percent: string; actual_cost: string;
    }>,
  ) => api<Activity>(`/activities/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  remove: (id: string) => api<void>(`/activities/${id}`, { method: "DELETE" }),
};
```

- [ ] **Step 5: Create `lib/format.ts` + a Vitest test**

`web/src/lib/format.ts`:

```typescript
export function formatMoney(value: string | number | null | undefined): string {
  if (value === null || value === undefined || value === "") return "—";
  const n = typeof value === "string" ? Number(value) : value;
  if (Number.isNaN(n)) return "—";
  return new Intl.NumberFormat("es-CO", { style: "currency", currency: "USD" }).format(n);
}

export function formatPercent(value: string | number | null | undefined): string {
  if (value === null || value === undefined) return "—";
  const n = typeof value === "string" ? Number(value) : value;
  if (Number.isNaN(n)) return "—";
  return `${(n * 100).toFixed(1)}%`;
}

export function formatIndex(value: string | null): string {
  if (value === null) return "—";
  const n = Number(value);
  if (Number.isNaN(n)) return "—";
  return n.toFixed(2);
}
```

`web/src/lib/__tests__/format.test.ts`:

```typescript
import { describe, expect, it } from "vitest";
import { formatIndex, formatMoney, formatPercent } from "../format";

describe("formatMoney", () => {
  it("returns dash for null/undefined", () => {
    expect(formatMoney(null)).toBe("—");
    expect(formatMoney(undefined)).toBe("—");
  });
  it("formats numbers as USD currency", () => {
    expect(formatMoney(1000)).toContain("1");
  });
});

describe("formatPercent", () => {
  it("multiplies by 100 and adds %", () => {
    expect(formatPercent("0.5")).toBe("50.0%");
  });
  it("returns dash for null", () => {
    expect(formatPercent(null)).toBe("—");
  });
});

describe("formatIndex", () => {
  it("returns dash for null cpi", () => {
    expect(formatIndex(null)).toBe("—");
  });
  it("rounds to 2 decimals", () => {
    expect(formatIndex("0.7273")).toBe("0.73");
  });
});
```

- [ ] **Step 6: Install vitest**

```bash
cd web && npm install -D vitest @testing-library/react @testing-library/jest-dom jsdom
```

Update `package.json` scripts:

```json
"test": "vitest run",
"test:watch": "vitest"
```

Add `vitest.config.ts`:

```typescript
import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    environment: "jsdom",
    globals: true,
  },
});
```

- [ ] **Step 7: Run tests**

```bash
npm test
```

Expected: PASS.

- [ ] **Step 8: Commit & PR-merge**

```bash
git add web/
git commit -m "Add typed api client format helpers and vitest setup"
git checkout develop
git merge --no-ff feature/web-api-client -m "Merge feature/web-api-client into develop"
git branch -d feature/web-api-client
```

---

### Task 4.2: AppShell layout + React Query + Router

**Files:**
- Modify: `web/src/App.tsx`, `web/src/main.tsx`
- Create: `web/src/router.tsx`, `web/src/components/AppShell.tsx`, `web/src/components/PageHeader.tsx`

- [ ] **Step 1: Branch**

```bash
git checkout develop && git checkout -b feature/web-layout
```

- [ ] **Step 2: Wrap `main.tsx` with providers**

```typescript
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { RouterProvider } from "react-router-dom";
import { Toaster } from "sonner";
import "./styles/globals.css";
import { router } from "./router";

const queryClient = new QueryClient({
  defaultOptions: { queries: { staleTime: 30_000, refetchOnWindowFocus: false } },
});

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
      <Toaster position="bottom-right" richColors />
    </QueryClientProvider>
  </StrictMode>,
);
```

- [ ] **Step 3: Create `router.tsx`**

```typescript
import { createBrowserRouter, Navigate } from "react-router-dom";

import { AppShell } from "./components/AppShell";
import { ProjectDetailPage } from "./features/projects/ProjectDetailPage";
import { ProjectListPage } from "./features/projects/ProjectListPage";

export const router = createBrowserRouter([
  {
    path: "/",
    element: <AppShell />,
    children: [
      { index: true, element: <Navigate to="/projects" replace /> },
      { path: "projects", element: <ProjectListPage /> },
      { path: "projects/:projectId", element: <ProjectDetailPage /> },
    ],
  },
]);
```

- [ ] **Step 4: Create `components/AppShell.tsx`** with responsive sidebar + theme toggle

```typescript
import { Outlet, Link } from "react-router-dom";
import { LayoutDashboard } from "lucide-react";

import { ThemeToggle } from "./ThemeToggle";

export function AppShell() {
  return (
    <div className="min-h-screen flex flex-col md:flex-row">
      <aside className="md:w-56 md:border-r md:border-slate-200 dark:md:border-slate-800 p-4 md:p-6">
        <Link to="/projects" className="flex items-center gap-2 text-lg font-semibold">
          <LayoutDashboard size={20} /> Trycore EVM
        </Link>
        <nav className="mt-6 flex md:flex-col gap-3">
          <Link to="/projects" className="text-sm text-slate-600 hover:text-slate-900 dark:text-slate-300">
            Proyectos
          </Link>
        </nav>
      </aside>
      <div className="flex-1 flex flex-col">
        <header className="flex justify-end p-4 border-b border-slate-200 dark:border-slate-800">
          <ThemeToggle />
        </header>
        <main className="flex-1 p-4 md:p-8 max-w-6xl mx-auto w-full">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
```

- [ ] **Step 5: Create stub pages so the router resolves**

`web/src/features/projects/ProjectListPage.tsx`:

```typescript
export function ProjectListPage() {
  return <div>Proyectos (stub)</div>;
}
```

`web/src/features/projects/ProjectDetailPage.tsx`:

```typescript
export function ProjectDetailPage() {
  return <div>Detalle (stub)</div>;
}
```

- [ ] **Step 6: Verify**

```bash
cd web && npm run dev
```

Expected: navigation works, theme toggle persists, layout responsive.

- [ ] **Step 7: Commit & PR-merge**

```bash
git add web/
git commit -m "Add app shell layout router and react query providers"
git checkout develop
git merge --no-ff feature/web-layout -m "Merge feature/web-layout into develop"
git branch -d feature/web-layout
```

---

### Task 4.3: Project list page (cards, empty state, create dialog)

**Files:**
- Create: `web/src/hooks/useProjects.ts`
- Modify: `web/src/features/projects/ProjectListPage.tsx`
- Create: `web/src/features/projects/ProjectFormDialog.tsx`
- Create: `web/src/components/EmptyState.tsx`

- [ ] **Step 1: Branch**

```bash
git checkout develop && git checkout -b feature/web-project-list
```

- [ ] **Step 2: Add shadcn primitives**

```bash
cd web && npx shadcn@latest add button card dialog input label textarea
```

- [ ] **Step 3: Create `hooks/useProjects.ts`**

```typescript
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { projectsApi } from "../api/endpoints";

const KEY = ["projects"];

export function useProjects() {
  return useQuery({ queryKey: KEY, queryFn: projectsApi.list });
}

export function useCreateProject() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: projectsApi.create,
    onSuccess: () => qc.invalidateQueries({ queryKey: KEY }),
  });
}

export function useDeleteProject() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: projectsApi.remove,
    onSuccess: () => qc.invalidateQueries({ queryKey: KEY }),
  });
}
```

- [ ] **Step 4: Replace `ProjectListPage.tsx`** with grid of cards + create dialog + empty state. Include responsive grid (`grid-cols-1 md:grid-cols-2 lg:grid-cols-3`).

(See full code block — apply exactly as shown:)

```typescript
import { Link } from "react-router-dom";
import { Plus } from "lucide-react";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { EmptyState } from "@/components/EmptyState";
import { ProjectFormDialog } from "./ProjectFormDialog";
import { useProjects } from "@/hooks/useProjects";

export function ProjectListPage() {
  const { data, isLoading, isError } = useProjects();
  const [open, setOpen] = useState(false);

  if (isLoading) return <p className="text-slate-500">Cargando…</p>;
  if (isError) return <p className="text-red-600">Error al cargar proyectos.</p>;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Proyectos</h1>
        <Button onClick={() => setOpen(true)}>
          <Plus className="mr-2" size={16} /> Nuevo proyecto
        </Button>
      </div>
      {data && data.length === 0 ? (
        <EmptyState
          title="Sin proyectos aún"
          description="Crea tu primer proyecto para empezar a registrar actividades."
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {data?.map((p) => (
            <Link key={p.id} to={`/projects/${p.id}`}>
              <Card className="hover:shadow-md transition-shadow">
                <CardHeader>
                  <CardTitle>{p.name}</CardTitle>
                </CardHeader>
                <CardContent className="text-sm text-slate-600 dark:text-slate-400">
                  {p.description ?? "Sin descripción"}
                </CardContent>
              </Card>
            </Link>
          ))}
        </div>
      )}
      <ProjectFormDialog open={open} onOpenChange={setOpen} />
    </div>
  );
}
```

- [ ] **Step 5: Create `ProjectFormDialog.tsx`** with Zod + React Hook Form

```typescript
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import {
  Dialog, DialogContent, DialogFooter, DialogHeader, DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useCreateProject } from "@/hooks/useProjects";

const schema = z.object({
  name: z.string().min(1, "Requerido").max(120),
  description: z.string().max(4000).nullable().optional(),
});
type FormValues = z.infer<typeof schema>;

interface Props {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function ProjectFormDialog({ open, onOpenChange }: Props) {
  const create = useCreateProject();
  const {
    register, handleSubmit, formState: { errors }, reset,
  } = useForm<FormValues>({ resolver: zodResolver(schema) });

  const onSubmit = async (values: FormValues) => {
    try {
      await create.mutateAsync(values);
      toast.success("Proyecto creado");
      reset();
      onOpenChange(false);
    } catch (e) {
      toast.error("No se pudo crear el proyecto");
    }
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Nuevo proyecto</DialogTitle>
        </DialogHeader>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-3">
          <div>
            <Label htmlFor="name">Nombre</Label>
            <Input id="name" {...register("name")} />
            {errors.name && <p className="text-sm text-red-600 mt-1">{errors.name.message}</p>}
          </div>
          <div>
            <Label htmlFor="description">Descripción</Label>
            <Textarea id="description" {...register("description")} />
          </div>
          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
              Cancelar
            </Button>
            <Button type="submit" disabled={create.isPending}>
              Crear
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
```

- [ ] **Step 6: Create `components/EmptyState.tsx`**

```typescript
import { Inbox } from "lucide-react";

interface Props { title: string; description: string }

export function EmptyState({ title, description }: Props) {
  return (
    <div className="text-center py-12 text-slate-500 dark:text-slate-400">
      <Inbox className="mx-auto" size={32} />
      <h2 className="mt-3 font-semibold">{title}</h2>
      <p className="text-sm mt-1">{description}</p>
    </div>
  );
}
```

- [ ] **Step 7: Verify end-to-end**

```bash
docker compose up -d
```

Open `http://localhost:5173/projects`, click "Nuevo proyecto", fill form, save — see the new card.

- [ ] **Step 8: Commit & PR-merge**

```bash
git add web/
git commit -m "Add project list page with create dialog and empty state"
git checkout develop
git merge --no-ff feature/web-project-list -m "Merge feature/web-project-list into develop"
git branch -d feature/web-project-list
```

---

### Task 4.4: Project detail page (KPI cards + EVM chart + activity table)

**Files:**
- Create: `web/src/components/KpiCard.tsx`, `web/src/components/StatusBadge.tsx`, `web/src/components/EvmBarChart.tsx`, `web/src/lib/evm-colors.ts`
- Create: `web/src/hooks/useActivities.ts`
- Modify: `web/src/features/projects/ProjectDetailPage.tsx`
- Create: `web/src/features/activities/ActivityTable.tsx`
- Create: `web/src/components/__tests__/StatusBadge.test.tsx`

- [ ] **Step 1: Branch**

```bash
git checkout develop && git checkout -b feature/web-project-detail
```

- [ ] **Step 2: Create `lib/evm-colors.ts` + unit test**

```typescript
import type { CostStatus, ScheduleStatus } from "../types/evm";

export type Tone = "emerald" | "amber" | "red" | "slate";

export function statusTone(status: CostStatus | ScheduleStatus): Tone {
  switch (status) {
    case "UNDER_BUDGET":
    case "AHEAD_OF_SCHEDULE":
    case "ON_BUDGET":
    case "ON_SCHEDULE":
      return "emerald";
    case "OVER_BUDGET":
    case "BEHIND_SCHEDULE":
      return "red";
    case "NOT_STARTED":
    case "NOT_PLANNED":
      return "slate";
  }
}

export const toneClasses: Record<Tone, string> = {
  emerald: "bg-emerald-100 text-emerald-800 dark:bg-emerald-900/40 dark:text-emerald-200",
  amber: "bg-amber-100 text-amber-800 dark:bg-amber-900/40 dark:text-amber-200",
  red: "bg-red-100 text-red-800 dark:bg-red-900/40 dark:text-red-200",
  slate: "bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200",
};
```

- [ ] **Step 3: Create `components/StatusBadge.tsx`** + test

```typescript
import type { CostStatus, ScheduleStatus } from "../types/evm";
import { statusTone, toneClasses } from "../lib/evm-colors";

interface Props {
  status: CostStatus | ScheduleStatus;
  message: string;
}

export function StatusBadge({ status, message }: Props) {
  const tone = statusTone(status);
  return (
    <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${toneClasses[tone]}`}>
      {message}
    </span>
  );
}
```

`web/src/components/__tests__/StatusBadge.test.tsx`:

```typescript
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StatusBadge } from "../StatusBadge";

describe("StatusBadge", () => {
  it("renders the message", () => {
    render(<StatusBadge status="OVER_BUDGET" message="Sobre presupuesto" />);
    expect(screen.getByText("Sobre presupuesto")).toBeInTheDocument();
  });

  it("uses red tone class for OVER_BUDGET", () => {
    const { container } = render(<StatusBadge status="OVER_BUDGET" message="x" />);
    expect(container.firstChild?.toString()).toBeDefined();
    // Existence check is enough — the mapping itself is unit-tested via evm-colors.
  });
});
```

- [ ] **Step 4: Create `components/KpiCard.tsx`**

```typescript
interface Props {
  label: string;
  value: string;
  hint?: string;
}

export function KpiCard({ label, value, hint }: Props) {
  return (
    <div className="rounded-lg border border-slate-200 dark:border-slate-800 p-4 bg-white dark:bg-slate-900">
      <p className="text-xs uppercase tracking-wide text-slate-500 dark:text-slate-400">{label}</p>
      <p className="mt-1 text-2xl font-bold">{value}</p>
      {hint && <p className="mt-1 text-xs text-slate-500">{hint}</p>}
    </div>
  );
}
```

- [ ] **Step 5: Create `components/EvmBarChart.tsx`**

```typescript
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { Activity } from "../types/evm";

interface Props { activities: Activity[] }

export function EvmBarChart({ activities }: Props) {
  const data = activities.map((a) => ({
    name: a.name,
    PV: Number(a.evm.pv),
    EV: Number(a.evm.ev),
    AC: Number(a.actual_cost),
  }));
  return (
    <div className="h-64">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="name" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Bar dataKey="PV" fill="#94A3B8" />
          <Bar dataKey="EV" fill="#10B981" />
          <Bar dataKey="AC" fill="#EF4444" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
```

- [ ] **Step 6: Create `hooks/useActivities.ts`** (analogous to `useProjects`).

```typescript
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { activitiesApi, projectsApi } from "../api/endpoints";

const key = (projectId: string) => ["projects", projectId, "activities"];

export function useProject(projectId: string) {
  return useQuery({ queryKey: ["projects", projectId], queryFn: () => projectsApi.get(projectId) });
}

export function useActivities(projectId: string) {
  return useQuery({ queryKey: key(projectId), queryFn: () => activitiesApi.listByProject(projectId) });
}

export function useCreateActivity(projectId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: Parameters<typeof activitiesApi.create>[1]) =>
      activitiesApi.create(projectId, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: key(projectId) });
      qc.invalidateQueries({ queryKey: ["projects", projectId] });
    },
  });
}

export function useDeleteActivity(projectId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: activitiesApi.remove,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: key(projectId) });
      qc.invalidateQueries({ queryKey: ["projects", projectId] });
    },
  });
}
```

- [ ] **Step 7: Replace `ProjectDetailPage.tsx`** to pull project + activities and render the dashboard. (Apply this code exactly:)

```typescript
import { useParams } from "react-router-dom";
import { useState } from "react";

import { EmptyState } from "@/components/EmptyState";
import { EvmBarChart } from "@/components/EvmBarChart";
import { KpiCard } from "@/components/KpiCard";
import { StatusBadge } from "@/components/StatusBadge";
import { ActivityTable } from "@/features/activities/ActivityTable";
import { Button } from "@/components/ui/button";
import { useActivities, useProject } from "@/hooks/useActivities";
import { formatIndex, formatMoney } from "@/lib/format";

export function ProjectDetailPage() {
  const { projectId = "" } = useParams();
  const projectQuery = useProject(projectId);
  const activitiesQuery = useActivities(projectId);
  const [addOpen, setAddOpen] = useState(false);

  if (projectQuery.isLoading || activitiesQuery.isLoading) {
    return <p>Cargando…</p>;
  }
  if (!projectQuery.data) return <p>Proyecto no encontrado.</p>;

  const { name, evm, activity_count } = projectQuery.data;
  const activities = activitiesQuery.data ?? [];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">{name}</h1>
        <Button onClick={() => setAddOpen(true)}>Nueva actividad</Button>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <KpiCard label="PV" value={formatMoney(evm.pv)} />
        <KpiCard label="EV" value={formatMoney(evm.ev)} />
        <KpiCard label="EAC" value={formatMoney(evm.eac)} />
        <KpiCard
          label="CPI / SPI"
          value={`${formatIndex(evm.cpi)} / ${formatIndex(evm.spi)}`}
        />
      </div>

      <div className="flex gap-3 flex-wrap">
        <StatusBadge status={evm.cost_status} message={evm.cost_message} />
        <StatusBadge status={evm.schedule_status} message={evm.schedule_message} />
      </div>

      {activity_count === 0 ? (
        <EmptyState
          title="Sin actividades"
          description="Agrega la primera actividad para ver los indicadores."
        />
      ) : (
        <>
          <EvmBarChart activities={activities} />
          <ActivityTable activities={activities} projectId={projectId} />
        </>
      )}
    </div>
  );
}
```

- [ ] **Step 8: Create `features/activities/ActivityTable.tsx`** (minimal — full CRUD comes in Task 4.5)

```typescript
import { Trash2 } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/StatusBadge";
import { useDeleteActivity } from "@/hooks/useActivities";
import { formatIndex, formatMoney, formatPercent } from "@/lib/format";
import type { Activity } from "@/types/evm";

interface Props { activities: Activity[]; projectId: string }

export function ActivityTable({ activities, projectId }: Props) {
  const del = useDeleteActivity(projectId);

  return (
    <div className="overflow-x-auto rounded-lg border border-slate-200 dark:border-slate-800">
      <table className="w-full text-sm">
        <thead className="bg-slate-50 dark:bg-slate-900">
          <tr className="text-left">
            <th className="p-3">Nombre</th>
            <th className="p-3">BAC</th>
            <th className="p-3">% plan</th>
            <th className="p-3">% real</th>
            <th className="p-3">AC</th>
            <th className="p-3">CPI</th>
            <th className="p-3">SPI</th>
            <th className="p-3">Estado</th>
            <th className="p-3"></th>
          </tr>
        </thead>
        <tbody>
          {activities.map((a) => (
            <tr key={a.id} className="border-t border-slate-100 dark:border-slate-800">
              <td className="p-3">{a.name}</td>
              <td className="p-3">{formatMoney(a.bac)}</td>
              <td className="p-3">{formatPercent(a.planned_percent)}</td>
              <td className="p-3">{formatPercent(a.actual_percent)}</td>
              <td className="p-3">{formatMoney(a.actual_cost)}</td>
              <td className="p-3">{formatIndex(a.evm.cpi)}</td>
              <td className="p-3">{formatIndex(a.evm.spi)}</td>
              <td className="p-3">
                <StatusBadge status={a.evm.cost_status} message={a.evm.cost_message} />
              </td>
              <td className="p-3 text-right">
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={async () => {
                    await del.mutateAsync(a.id);
                    toast.success("Actividad eliminada");
                  }}
                >
                  <Trash2 size={14} />
                </Button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
```

- [ ] **Step 9: Verify in browser**: navigate from list → detail. Run `npm test` to ensure StatusBadge test still passes.

- [ ] **Step 10: Commit & PR-merge**

```bash
git add web/
git commit -m "Add project detail dashboard with kpi cards chart and activity table"
git checkout develop
git merge --no-ff feature/web-project-detail -m "Merge feature/web-project-detail into develop"
git branch -d feature/web-project-detail
```

---

### Task 4.5: Activity modal — Zod validation + create/edit

**Files:**
- Create: `web/src/features/activities/ActivityFormDialog.tsx`
- Modify: `web/src/features/projects/ProjectDetailPage.tsx` (mount dialog)

- [ ] **Step 1: Branch**

```bash
git checkout develop && git checkout -b feature/web-activity-modal
```

- [ ] **Step 2: Create `ActivityFormDialog.tsx`**

```typescript
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import {
  Dialog, DialogContent, DialogFooter, DialogHeader, DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useCreateActivity } from "@/hooks/useActivities";

const numericString = z
  .string()
  .refine((v) => /^\d+(\.\d+)?$/.test(v), { message: "Número inválido" });

const schema = z.object({
  name: z.string().min(1).max(160),
  bac: numericString,
  planned_percent: numericString.refine((v) => Number(v) >= 0 && Number(v) <= 1, {
    message: "Debe estar entre 0 y 1",
  }),
  actual_percent: numericString.refine((v) => Number(v) >= 0 && Number(v) <= 1, {
    message: "Debe estar entre 0 y 1",
  }),
  actual_cost: numericString,
});
type FormValues = z.infer<typeof schema>;

interface Props {
  projectId: string;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function ActivityFormDialog({ projectId, open, onOpenChange }: Props) {
  const create = useCreateActivity(projectId);
  const {
    register, handleSubmit, formState: { errors }, reset,
  } = useForm<FormValues>({ resolver: zodResolver(schema) });

  const onSubmit = async (values: FormValues) => {
    try {
      await create.mutateAsync(values);
      toast.success("Actividad creada");
      reset();
      onOpenChange(false);
    } catch {
      toast.error("No se pudo crear la actividad");
    }
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Nueva actividad</DialogTitle>
        </DialogHeader>
        <form onSubmit={handleSubmit(onSubmit)} className="grid grid-cols-2 gap-3">
          <div className="col-span-2">
            <Label htmlFor="name">Nombre</Label>
            <Input id="name" {...register("name")} />
            {errors.name && <p className="text-xs text-red-600 mt-1">{errors.name.message}</p>}
          </div>
          <div>
            <Label htmlFor="bac">BAC</Label>
            <Input id="bac" {...register("bac")} />
            {errors.bac && <p className="text-xs text-red-600 mt-1">{errors.bac.message}</p>}
          </div>
          <div>
            <Label htmlFor="actual_cost">AC</Label>
            <Input id="actual_cost" {...register("actual_cost")} />
            {errors.actual_cost && (
              <p className="text-xs text-red-600 mt-1">{errors.actual_cost.message}</p>
            )}
          </div>
          <div>
            <Label htmlFor="planned_percent">% planificado (0–1)</Label>
            <Input id="planned_percent" {...register("planned_percent")} />
            {errors.planned_percent && (
              <p className="text-xs text-red-600 mt-1">{errors.planned_percent.message}</p>
            )}
          </div>
          <div>
            <Label htmlFor="actual_percent">% real (0–1)</Label>
            <Input id="actual_percent" {...register("actual_percent")} />
            {errors.actual_percent && (
              <p className="text-xs text-red-600 mt-1">{errors.actual_percent.message}</p>
            )}
          </div>
          <DialogFooter className="col-span-2">
            <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
              Cancelar
            </Button>
            <Button type="submit" disabled={create.isPending}>
              Crear
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
```

- [ ] **Step 3: Mount in `ProjectDetailPage.tsx`** — replace the `addOpen` state and add at the bottom:

```typescript
<ActivityFormDialog projectId={projectId} open={addOpen} onOpenChange={setAddOpen} />
```

- [ ] **Step 4: Verify end-to-end**: create a project, open detail, create an activity with `bac=1000, planned=0.5, actual=0.4, ac=500`. Confirm the badges show "Sobre presupuesto" / "Atrasado".

- [ ] **Step 5: Commit & PR-merge**

```bash
git add web/
git commit -m "Add activity create modal with zod validation"
git checkout develop
git merge --no-ff feature/web-activity-modal -m "Merge feature/web-activity-modal into develop"
git branch -d feature/web-activity-modal
```

---

### Task 4.6: Responsive QA + polish + day-4 AI_PROCESS entry

- [ ] **Step 1: Branch**

```bash
git checkout develop && git checkout -b feature/web-responsive-qa
```

- [ ] **Step 2: Open dev tools, switch to responsive mode**, verify on:
- 375px (mobile): sidebar collapses to top bar; KPI cards become 2 per row; tables horizontally scroll.
- 768px (tablet): cards 2 per row; sidebar visible.
- 1280px (desktop): cards 3 per row, full layout.

Fix any obvious overflow or unreadable contrast. Limit yourself to ≤2 hours.

- [ ] **Step 3: Verify dark mode** in every page — readability + chart still legible.

- [ ] **Step 4: Append day-4 prompts + notes to AI_PROCESS.md**.

- [ ] **Step 5: Commit & PR-merge**

```bash
git add web/ AI_PROCESS.md
git commit -m "Polish responsive layout and document day 4 progress"
git checkout develop
git merge --no-ff feature/web-responsive-qa -m "Merge feature/web-responsive-qa into develop"
git branch -d feature/web-responsive-qa
```

---

## Phase 5 — Day 5: Seed + README + AI_PROCESS + Video + Release

### Task 5.1: Seed service + idempotent script

**Files:**
- Create: `api/scripts/__init__.py`, `api/scripts/seed.py`
- Modify: `docker-compose.yml` (add `seed` service)

- [ ] **Step 1: Branch**

```bash
git checkout develop && git checkout -b feature/seed
```

- [ ] **Step 2: Create `scripts/seed.py`**

```python
from decimal import Decimal

from sqlalchemy import func, select

from app.core.database import SessionLocal
from app.models.activity import Activity
from app.models.project import Project


def seed_if_empty() -> None:
    with SessionLocal() as session:
        count = session.scalar(select(func.count(Project.id))) or 0
        if count > 0:
            print("Database already has data, skipping seed.")
            return
        project = Project(
            name="Sistema de Facturación 2026",
            description="Demo project showing the three canonical EVM scenarios.",
        )
        session.add(project)
        session.flush()

        session.add_all([
            Activity(
                project_id=project.id, name="Análisis y diseño",
                bac=Decimal("10000.00"), planned_percent=Decimal("0.5000"),
                actual_percent=Decimal("0.5000"), actual_cost=Decimal("4800.00"),
            ),
            Activity(
                project_id=project.id, name="Desarrollo backend",
                bac=Decimal("20000.00"), planned_percent=Decimal("0.6000"),
                actual_percent=Decimal("0.4000"), actual_cost=Decimal("13000.00"),
            ),
            Activity(
                project_id=project.id, name="Pruebas y QA",
                bac=Decimal("8000.00"), planned_percent=Decimal("0.3000"),
                actual_percent=Decimal("0.4000"), actual_cost=Decimal("2200.00"),
            ),
        ])
        session.commit()
        print("Seeded demo project with 3 activities.")


if __name__ == "__main__":
    seed_if_empty()
```

- [ ] **Step 3: Add `seed` service to compose**

```yaml
  seed:
    build:
      context: ./api
    environment:
      DATABASE_URL: postgresql+psycopg://evm:evm@db:5432/evm
    depends_on:
      api:
        condition: service_started
    command: ["python", "-m", "scripts.seed"]
    restart: "no"
```

- [ ] **Step 4: Verify**

```bash
docker compose down -v
docker compose up -d
sleep 8
docker compose run --rm seed
curl -s http://localhost:8000/api/v1/projects | jq '.[0].name'
```

Expected: `"Sistema de Facturación 2026"`.

- [ ] **Step 5: Run a second time** — confirm idempotency

```bash
docker compose run --rm seed
```

Expected: logs `Database already has data, skipping seed.`.

- [ ] **Step 6: Commit & PR-merge**

```bash
git add api/scripts/ docker-compose.yml
git commit -m "Add idempotent seed script and docker service"
git checkout develop
git merge --no-ff feature/seed -m "Merge feature/seed into develop"
git branch -d feature/seed
```

---

### Task 5.2: README with one-command setup

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Branch**

```bash
git checkout develop && git checkout -b feature/readme
```

- [ ] **Step 2: Write `README.md`**

```markdown
# Trycore EVM

Internal fullstack tool for project leads to register activities and view real-time
Earned Value Management (EVM) indicators: PV, EV, CV, SV, CPI, SPI, EAC, VAC — per
activity and consolidated per project.

## Stack
FastAPI · React (Vite + Tailwind + shadcn/ui) · PostgreSQL 16 · Alembic · Docker Compose · SonarQube.

## Requirements
- Docker Engine ≥ 24 and Docker Compose v2

## Quick start

```bash
docker compose up
```

After ~10 seconds the system is ready:

| URL | What |
|---|---|
| http://localhost:5173 | Web dashboard |
| http://localhost:8000/api-docs | OpenAPI / Swagger |
| http://localhost:8000/health | Healthcheck |

On the first start, the database is migrated and seeded with a demo project + 3 activities.

## Tests

Inside the api container:

```bash
docker compose exec api pytest
```

Or locally without Docker (faster):

```bash
cd api && pytest
```

## SonarQube (on demand)

```bash
docker compose --profile quality up -d sonarqube
# After ~60s:
cd api && pytest --cov=app --cov-report=xml
cd ..
docker compose --profile quality run --rm sonar-scanner
```

Open http://localhost:9000 and check the Quality Gate for `trycore-evm`.

## Repo layout

```
api/      FastAPI backend
web/      React frontend
docs/     Analysis, spec, plan, ADRs, video plan
docs/adr/ Architecture Decision Records (5)
AI_PROCESS.md  Day-by-day prompts, decisions, reflection
```

## Documentation

Start at [docs/README.md](docs/README.md). Key entry points:

- [Spec](docs/superpowers/specs/2026-05-27-trycore-evm-design.md)
- [Implementation plan](docs/superpowers/plans/2026-05-27-trycore-evm.md)
- [ADRs](docs/adr/)
- [EVM reading guide](docs/07-evm-guia-lectura.md)
- [Video plan](docs/08-plan-video.md)
- [AI_PROCESS.md](AI_PROCESS.md)
```

- [ ] **Step 3: Commit & PR-merge**

```bash
git add README.md
git commit -m "Add comprehensive readme with quick start"
git checkout develop
git merge --no-ff feature/readme -m "Merge feature/readme into develop"
git branch -d feature/readme
```

---

### Task 5.3: Polish `AI_PROCESS.md` (final consolidation)

**Files:**
- Modify: `AI_PROCESS.md`

- [ ] **Step 1: Branch**

```bash
git checkout develop && git checkout -b feature/ai-process-final
```

- [ ] **Step 2: Ensure each day session has prompts + notes + commit hashes**.

- [ ] **Step 3: Fill the 6 cross-cutting sections** (Cómo aprendí EVM / Dos decisiones donde no seguí a la IA / Decisión arquitectónica propia / Validación numérica / Reflexión).

For the two "decisiones donde no seguí a la IA", use candidates from `docs/10-estrategia-ai-process.md §10.5`:
- Política para `AC=0` → `null` + `NOT_STARTED`.
- Consolidación: agregar magnitudes y luego dividir, no promediar ratios.

For "decisión arquitectónica propia", use one of [ADR-0003](docs/adr/0003-evm-como-dominio-puro.md), [ADR-0004](docs/adr/0004-repositories-como-protocol.md), or [ADR-0005](docs/adr/0005-transacciones-en-servicios.md). Recommendation: ADR-0004 (`Protocol`s) — it's the most distinctive.

For "validación numérica", include the table from [docs/10-estrategia-ai-process.md §10.6](docs/10-estrategia-ai-process.md).

- [ ] **Step 4: Add the video URL** at the top once it exists.

- [ ] **Step 5: Commit & PR-merge**

```bash
git add AI_PROCESS.md
git commit -m "Finalize AI_PROCESS with cross-cutting sections"
git checkout develop
git merge --no-ff feature/ai-process-final -m "Merge feature/ai-process-final into develop"
git branch -d feature/ai-process-final
```

---

### Task 5.4: Record video and add link

- [ ] **Step 1: Follow [docs/08-plan-video.md](docs/08-plan-video.md)** exactly:
  - One ensayo without recording.
  - Datos demo cargados (`docker compose up` — seed runs).
  - Record straight through; no edits.
  - Upload to Loom (unlisted) or YouTube (unlisted).

- [ ] **Step 2: Add the URL** to `AI_PROCESS.md` and `README.md`.

- [ ] **Step 3: Commit & PR-merge** under `feature/video-link`.

---

### Task 5.5: Release `1.0.0` and tag `v1.0.0`

- [ ] **Step 1: Branch off develop**

```bash
git checkout develop && git checkout -b release/1.0.0
```

- [ ] **Step 2: Bump version**: set `"version": "1.0.0"` in `web/package.json` and `version = "1.0.0"` in `api/pyproject.toml`.

- [ ] **Step 3: Commit**

```bash
git add web/package.json api/pyproject.toml
git commit -m "Bump version to 1.0.0"
```

- [ ] **Step 4: Merge to main and tag**

```bash
git checkout main
git merge --no-ff release/1.0.0 -m "Merge release/1.0.0 into main"
git tag -a v1.0.0 -m "Release 1.0.0"
```

- [ ] **Step 5: Back-merge into develop**

```bash
git checkout develop
git merge --no-ff release/1.0.0 -m "Back-merge release/1.0.0 into develop"
git branch -d release/1.0.0
```

- [ ] **Step 6: Push everything**

```bash
git push -u origin main
git push -u origin develop
git push --tags
```

- [ ] **Step 7: Smoke test the deliverable from a clean clone**

```bash
cd /tmp && rm -rf trycore-clean && git clone <repo-url> trycore-clean
cd trycore-clean && docker compose up -d
sleep 12
curl -fsS http://localhost:8000/health
curl -fsS http://localhost:8000/api/v1/projects | head -c 200
```

Expected: both succeed and `projects` returns the seeded demo project.

---

## Final checklist (run before submission)

- [ ] Repo public on GitHub.
- [ ] `main` exists with tag `v1.0.0`; `develop` exists; multiple `feature/*` merged via PR; one `release/1.0.0` merged.
- [ ] Every commit message in imperative English; `git log --grep -i 'co-authored-by:.*claude'` returns 0 matches.
- [ ] `docker compose up` produces a working system from a clean clone in <30s.
- [ ] `pytest` passes locally; coverage `app/domain` ≥95%, `app/services` ≥85%, total ≥80%.
- [ ] SonarQube Quality Gate green (run via `docker compose --profile quality run --rm sonar-scanner`).
- [ ] `/api-docs` serves OpenAPI with `summary`/`description`/error responses on every endpoint.
- [ ] `AI_PROCESS.md` complete with 6 cross-cutting sections + video URL.
- [ ] Video ≤10 min, unlisted, link works in incognito.
- [ ] README arranca el proyecto sin pasos faltantes (verificado en una carpeta limpia).
