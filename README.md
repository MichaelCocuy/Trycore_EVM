# Trycore EVM

Internal fullstack tool for project leads to register activities and view real-time
Earned Value Management (EVM) indicators: PV, EV, CV, SV, CPI, SPI, EAC, VAC — per
activity and consolidated per project.

## Stack

- **Backend:** Python 3.12 + FastAPI + SQLAlchemy 2.x + Alembic + Pydantic v2
- **Frontend:** React 19 + Vite + TypeScript + Tailwind CSS + shadcn/ui + TanStack Query + Recharts
- **Database:** PostgreSQL 16
- **Quality:** SonarQube Community (Docker, on-demand)

## Requirements

Docker Engine ≥ 24 and Docker Compose v2. Nothing else.

## Quick start

```bash
docker compose up
```

After ~15 seconds the system is ready:

| URL | Description |
|---|---|
| http://localhost:5173 | Web dashboard |
| http://localhost:8000/api-docs | OpenAPI / Swagger UI |
| http://localhost:8000/redoc | ReDoc UI |
| http://localhost:8000/openapi.json | OpenAPI JSON spec |
| http://localhost:8000/health | Healthcheck |

On first start, the database is migrated automatically and seeded with a demo project
("Sistema de Facturación 2026") plus 3 activities representing the three canonical
EVM scenarios (sano, sobrecosto + atrasado, adelantado + eficiente).

## Run tests

Inside the api container:

```bash
docker compose exec api pytest
```

Locally without Docker (faster — useful during development):

```bash
cd api && pytest
```

Frontend tests:

```bash
cd web && npm test
```

Test totals (as of release):
- Backend: 64 tests (46 unit + 18 integration), domain 100% / services 97-98% / total 98% coverage
- Frontend: 11 tests (format helpers + StatusBadge + 4 EVM parity tests proving the TS port matches the Python domain)

## SonarQube (on demand)

SonarQube is in a separate compose profile so it doesn't start by default (it needs ~2GB RAM).

```bash
# Start the SonarQube server
docker compose --profile quality up -d sonarqube

# Wait ~60-90 seconds for SonarQube to become healthy
until curl -sf http://localhost:9000/api/system/status | grep -q '"status":"UP"'; do sleep 5; done

# Generate coverage report
cd api && pytest --cov=app --cov-report=xml
cd ..

# Run the scanner
docker compose --profile quality run --rm sonar-scanner
```

Open http://localhost:9000 (admin/admin on first login — change the password when prompted).

The Quality Gate target for this project: Coverage ≥ 80%, Bugs = 0, Vulnerabilities = 0,
Code Smells < 10, Maintainability A. At v1.0.1 the gate is **OK (green)**.

## Repository layout

```
trycore-evm/
├── api/                  FastAPI backend
│   ├── app/
│   │   ├── api/v1/       Routers
│   │   ├── core/         Config, database, dependencies, exceptions
│   │   ├── domain/       Pure EVM logic (status enums + calculate + consolidate)
│   │   ├── models/       SQLAlchemy entities
│   │   ├── repositories/ Protocols + SQLAlchemy implementations
│   │   ├── schemas/      Pydantic DTOs
│   │   └── services/     Use cases with transactions
│   ├── migrations/       Alembic
│   ├── scripts/          seed.py (idempotent)
│   └── tests/            unit/ + integration/
├── web/                  React frontend
│   └── src/
│       ├── api/          Typed HTTP client
│       ├── components/   UI primitives (shadcn/ui) + KpiCard, StatusBadge, EvmBarChart, EvmHealthMatrix
│       ├── features/     projects + activities pages
│       ├── hooks/        useProjects, useActivities, useTheme
│       └── lib/          format, evm-colors, TS port of the domain
├── docs/                 Analysis, spec, plan, ADRs, video plan
│   └── adr/              5 Architecture Decision Records
├── docker-compose.yml    db + api + web + seed + (sonarqube, sonar-scanner under "quality" profile)
├── AI_PROCESS.md         Day-by-day diary of prompts, decisions, reflection
├── sonar-project.properties
├── .githooks/commit-msg  Rejects "Co-Authored-By: Claude" trailers
└── README.md             (this file)
```

## Architecture highlights

Three load-bearing decisions are documented as ADRs:

- **[ADR-0003](docs/adr/0003-evm-como-dominio-puro.md):** EVM as a pure domain layer.
  The 8 indicators are derived on every read from the 4 inputs (BAC, planned %, actual %, AC).
  No persisted EVM columns — eliminates consistency windows and migration overhead.
- **[ADR-0004](docs/adr/0004-repositories-como-protocol.md):** Repositories as `typing.Protocol`s
  with a separate SQLAlchemy implementation. Services depend on the contract, not on SQLAlchemy.
  Unit tests inject `InMemoryRepository` and run in milliseconds without a database.
- **[ADR-0005](docs/adr/0005-transacciones-en-servicios.md):** Transactions managed in services.
  Repositories only `add` / `flush`; services `commit` / `rollback`. One transactional control
  point per use case.

The frontend ships a TypeScript port of the EVM calculation (`web/src/lib/evm.ts`) so the
activity-creation modal can show a live preview of indicators as the user types. 4 parity
tests prove it matches the Python domain bit-for-bit on the canonical scenarios.

## Documentation

Start at [docs/README.md](docs/README.md). Key entry points:

- [Spec](docs/superpowers/specs/2026-05-27-trycore-evm-design.md) — approved design
- [Implementation plan](docs/superpowers/plans/2026-05-27-trycore-evm.md) — bite-sized tasks
- [ADRs](docs/adr/) — 5 architectural decisions
- [EVM reading guide](docs/07-evm-guia-lectura.md) — concepts, mapping to the code, improvement catalog
- [Video plan](docs/08-plan-video.md) — guion for the 10-minute submission video
- [AI_PROCESS.md](AI_PROCESS.md) — prompts, decisions where I diverged from the AI, validation, reflection

## Commit conventions

All commits in this repository:
- Use imperative English (`Add EVM calculator service`, not `Added`/`Adding`/`adds`).
- Are ≤72 characters on the first line.
- Contain no `Co-Authored-By: Claude` trailers — enforced by `.githooks/commit-msg`.
- Land on `develop` via no-ff merge from `feature/*` branches. `main` is the production
  branch; only `release/x.y.z` branches merge in.
