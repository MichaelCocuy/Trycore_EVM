# Spec — Trycore EVM (Earned Value Management)

- **Fecha:** 2026-05-27
- **Estado:** Aprobado (4 secciones aprobadas en brainstorming)
- **Prueba técnica:** Ingeniero de Desarrollo — Trycore Colombia
- **Plazo:** 5 días calendario (entrega objetivo: 2026-05-31, buffer: 2026-06-01)

## Resumen ejecutivo

Aplicación fullstack para que líderes de proyecto registren actividades y vean en tiempo real indicadores de Earned Value Management (EVM) — PV, EV, CV, SV, CPI, SPI, EAC, VAC — por actividad y consolidados por proyecto.

- **Backend:** FastAPI + SQLAlchemy 2.x + Alembic + Pydantic v2 + PostgreSQL 16.
- **Frontend:** React + Vite + TypeScript + Tailwind + shadcn/ui + TanStack Query + Recharts.
- **Infra:** Docker Compose (un solo comando levanta todo, BD se auto-inicializa).
- **Calidad:** SonarQube on-demand + ruff/black + eslint/prettier.
- **Tests:** unitarios densos (≥95% en `domain/`, ≥85% en `services/`) + 1 test de integración por endpoint con FastAPI TestClient + SQLite en memoria.
- **Gitflow estricto** con triple defensa para evitar `Co-Authored-By: Claude` en commits.

El peso evaluativo recae sobre el video (≤10 min, sin lectura), el `AI_PROCESS.md` (prompts textuales día a día, no post-hoc) y la claridad del código.

---

## 1. Alcance

### 1.1 Núcleo (obligatorio)

**Backend**
- CRUD de proyectos: `POST/GET/PATCH/DELETE /api/v1/projects[/{id}]`.
- CRUD de actividades anidadas: `POST/GET /api/v1/projects/{id}/activities`, `PATCH/DELETE /api/v1/activities/{id}`.
- Cálculo automático de los 8 indicadores EVM por actividad.
- Cálculo consolidado por proyecto (agrega magnitudes y luego divide; nunca promedia ratios).
- Interpretación textual de CPI y SPI mediante enums (`CostStatus`, `ScheduleStatus`).
- OpenAPI / Swagger accesible en `/api-docs`.

**Frontend**
- Lista de proyectos con tarjetas responsive y mini-KPIs.
- Detalle de proyecto con KPI cards consolidados, tabla de actividades con indicadores, gráfica de barras agrupadas PV/EV/AC, badges semafóricos para CPI/SPI.
- Modal CRUD para actividades con validación Zod en vivo.
- Responsive en 3 breakpoints (375 / 768 / 1280 px).
- Modo claro/oscuro persistido en localStorage.
- Notificaciones toast (sonner) para feedback de operaciones.

**Infraestructura**
- `docker compose up` levanta `db` + `api` + `web` + servicio `seed` one-shot.
- BD se construye, migra y siembra automáticamente en el primer arranque.
- Sin redes Docker custom — red por defecto del compose.
- SonarQube como servicio con perfil `quality` (no levanta por defecto).
- Volumen persistente para datos de Postgres.

**Calidad y proceso**
- Cobertura ≥95% en `app/domain/`, ≥85% en `app/services/`, ≥80% agregado.
- Un test de integración por endpoint (caso feliz + caso error), TestClient + SQLite memoria.
- SonarQube Quality Gate: coverage ≥80%, bugs=0, vulnerabilities=0, code smells <10, maintainability rating A.
- Gitflow estricto: `main`/`develop`/`feature/*`/`release/1.0.0`, commits en imperativo en inglés.
- Triple defensa anti `Co-Authored-By: Claude`: settings + `.gitmessage` + hook `commit-msg`.

**Documentación**
- `README.md` con un solo comando de arranque y troubleshooting.
- `AI_PROCESS.md` vivido día a día (no post-hoc) con prompts textuales.
- 5 ADRs en `docs/adr/` documentando decisiones arquitectónicas significativas.
- Video ≤10 min con guion en bullets, sin texto a leer.

### 1.2 Diferidos — decisión al cierre del día 3

Catálogo completo en [docs/07-evm-guia-lectura.md §C](../../07-evm-guia-lectura.md). El día 3, tras cerrar el núcleo del backend, se elige 0-3 mejoras según tiempo disponible:

- **Recomendación priorizada para video:**
  1. Preview EVM en vivo en el modal (cálculo en cliente con la fórmula del dominio portada a TS).
  2. Matriz 2×2 CPI vs SPI como visualización adicional.
  3. CI con GitHub Actions corriendo linters + tests en cada PR.

- **Otras opciones:** doble cálculo de validación frontend↔backend, filtros/ordenamiento por estado, property-based tests con `hypothesis`, exportación CSV, endpoint `/projects/{id}/evm` dedicado, healthcheck enriquecido, errores estilo RFC 7807.

### 1.3 Fuera de scope (explícito)

Autenticación / multi-usuario, despliegue cloud, i18n, mobile nativa, WebSockets, historial de snapshots EVM (a menos que se decida en día 3), persistencia de indicadores derivados, modelo predictivo de EAC con ML.

---

## 2. Arquitectura

### 2.1 Topología

Monorepo orquestado por Docker Compose en la red por defecto del compose. Tres contenedores principales (`db`, `api`, `web`) + un servicio one-shot (`seed`) + un servicio on-demand bajo perfil `quality` (`sonarqube` + `sonar-scanner`).

```
prueba_tecnica/
├── api/                      # FastAPI app
│   ├── app/
│   ├── alembic.ini
│   ├── migrations/
│   ├── scripts/seed.py
│   ├── tests/
│   ├── Dockerfile
│   ├── entrypoint.sh
│   └── pyproject.toml
├── web/                      # React app
│   ├── src/
│   ├── Dockerfile
│   ├── package.json
│   └── tailwind.config.ts
├── docs/                     # documentación ya escrita
│   └── adr/                  # 5 ADRs
├── docker-compose.yml
├── sonar-project.properties
├── AI_PROCESS.md
├── README.md
└── .githooks/commit-msg      # bloqueo de Co-Authored-By
```

### 2.2 Capas del backend

Las dependencias van estrictamente hacia abajo. Cada flecha lee como "depende de".

```
api/v1/  →  schemas/  →  services/  →  repositories/protocols.py
                              ↓                    ↑
                          domain/      repositories/sqlalchemy/
                          (puro)             (depende de models/)
```

| Capa | Responsabilidad | Importa | No importa |
|---|---|---|---|
| `api/v1/` | Routers FastAPI, orquestación pura | `schemas/`, `services/`, `core/dependencies` | `models/`, `repositories/` |
| `schemas/` | DTOs Pydantic request/response | Pydantic, `domain/status` (enums) | `models/` |
| `services/` | Casos de uso + transacciones | `domain/`, `repositories/protocols`, `models/` (para construir) | `sqlalchemy` directo |
| `domain/` | Cálculo EVM puro sobre `Decimal` + enums | `decimal`, `enum`, `typing`, `dataclasses` | **nada del proyecto** |
| `repositories/protocols.py` | Contratos `Protocol` | `typing.Protocol`, `models/` | SQLAlchemy |
| `repositories/sqlalchemy/` | Implementación concreta con `selectinload` | SQLAlchemy, `models/`, `protocols` | — |
| `models/` | Entidades SQLAlchemy ORM | SQLAlchemy | — |
| `core/` | Config, DB session, dependencies, exception handlers | settings, FastAPI | lógica de negocio |

### 2.3 Decisiones arquitectónicas significativas (con ADR)

| ADR | Decisión | Por qué |
|---|---|---|
| [0001](../../adr/0001-stack.md) | FastAPI + React + Postgres | Velocidad de desarrollo + OpenAPI gratis |
| [0002](../../adr/0002-decimal-no-float.md) | `NUMERIC`/`Decimal` en todo el dominio | Sin errores de coma flotante en cálculos financieros |
| [0003](../../adr/0003-evm-como-dominio-puro.md) | EVM como dominio puro, calculado on-read | Consistencia + testabilidad + cero migraciones al ajustar políticas |
| [0004](../../adr/0004-repositories-como-protocol.md) | Repositories como `Protocol` + impl separada | Inversión de dependencias real; services testeables sin BD |
| [0005](../../adr/0005-transacciones-en-servicios.md) | Transacciones en `services/`, no en repositories | Atomicidad de casos de uso compuestos; punto único de control |

### 2.4 Modelo de datos

**Tabla `projects`**

| Columna | Tipo | Restricciones |
|---|---|---|
| `id` | `UUID` | PK |
| `name` | `VARCHAR(120)` | NOT NULL |
| `description` | `TEXT` | NULL |
| `created_at` | `TIMESTAMPTZ` | DEFAULT `now()` |
| `updated_at` | `TIMESTAMPTZ` | DEFAULT `now()`, autoupdate |

**Tabla `activities`**

| Columna | Tipo | Restricciones |
|---|---|---|
| `id` | `UUID` | PK |
| `project_id` | `UUID` | FK `projects.id`, ON DELETE CASCADE, indexed |
| `name` | `VARCHAR(160)` | NOT NULL |
| `bac` | `NUMERIC(14, 2)` | CHECK ≥ 0 |
| `planned_percent` | `NUMERIC(5, 4)` | CHECK BETWEEN 0 AND 1 |
| `actual_percent` | `NUMERIC(5, 4)` | CHECK BETWEEN 0 AND 1 |
| `actual_cost` | `NUMERIC(14, 2)` | CHECK ≥ 0 |
| `created_at` | `TIMESTAMPTZ` | DEFAULT `now()` |
| `updated_at` | `TIMESTAMPTZ` | DEFAULT `now()`, autoupdate |

**Sin tabla de indicadores EVM** — son calculados on-read ([ADR-0003](../../adr/0003-evm-como-dominio-puro.md)).

### 2.5 Contrato API REST

| Método | Path | Descripción | Códigos |
|---|---|---|---|
| `POST` | `/api/v1/projects` | Crear proyecto | 201, 422 |
| `GET` | `/api/v1/projects` | Listar proyectos (sin actividades) | 200 |
| `GET` | `/api/v1/projects/{id}` | Detalle con EVM consolidado | 200, 404 |
| `PATCH` | `/api/v1/projects/{id}` | Editar nombre/descripción | 200, 404, 422 |
| `DELETE` | `/api/v1/projects/{id}` | Eliminar (cascade) | 204, 404 |
| `POST` | `/api/v1/projects/{id}/activities` | Crear actividad | 201, 404, 422 |
| `GET` | `/api/v1/projects/{id}/activities` | Listar actividades con EVM | 200, 404 |
| `PATCH` | `/api/v1/activities/{id}` | Editar actividad | 200, 404, 422 |
| `DELETE` | `/api/v1/activities/{id}` | Eliminar actividad | 204, 404 |
| `GET` | `/health` | Healthcheck (incluye estado DB) | 200, 503 |

**Schema de respuesta — actividad con EVM**:

```json
{
  "id": "uuid",
  "project_id": "uuid",
  "name": "string",
  "bac": 10000.00,
  "planned_percent": 0.50,
  "actual_percent": 0.40,
  "actual_cost": 5500.00,
  "evm": {
    "pv": 5000.00, "ev": 4000.00, "cv": -1500.00, "sv": -1000.00,
    "cpi": 0.7273, "spi": 0.8000, "eac": 13750.00, "vac": -3750.00,
    "cost_status": "OVER_BUDGET", "cost_message": "Sobre presupuesto",
    "schedule_status": "BEHIND_SCHEDULE", "schedule_message": "Atrasado"
  }
}
```

`cost_status` y `schedule_status` vienen de los enums `CostStatus` y `ScheduleStatus` en `app/domain/status.py`.

### 2.6 Reglas del dominio EVM

**Funciones puras** en `app/domain/evm.py`:

```python
def calculate(
    bac: Decimal,
    planned_percent: Decimal,
    actual_percent: Decimal,
    actual_cost: Decimal,
) -> EvmResult: ...

def consolidate(inputs: Iterable[ActivityInputs]) -> EvmResult: ...
```

**Fórmulas** (sobre `Decimal`, sin floats):

| Indicador | Fórmula |
|---|---|
| PV | `planned_percent × bac` |
| EV | `actual_percent × bac` |
| CV | `EV − AC` |
| SV | `EV − PV` |
| CPI | `EV / AC` (null si AC=0) |
| SPI | `EV / PV` (null si PV=0) |
| EAC | `BAC / CPI` (null si CPI null o 0) |
| VAC | `BAC − EAC` (null si EAC null) |

**Consolidación a nivel proyecto**: agrega `Σ PV`, `Σ EV`, `Σ AC`, `Σ BAC` y luego divide. **Nunca promedia ratios.**

**Casos borde**:

| Caso | Política | Estado |
|---|---|---|
| `AC = 0` | `CPI=null`, `EAC=null`, `VAC=null` | `CostStatus.NOT_STARTED` |
| `PV = 0` | `SPI=null` | `ScheduleStatus.NOT_PLANNED` |
| `EV = 0, AC > 0` | `CPI=0` | `CostStatus.OVER_BUDGET` |
| Sin actividades | Todos `null` o `0` | `CostStatus.NO_ACTIVITIES` |
| `actual_% > 1` | Rechazar | 422 desde Pydantic |
| `actual_% < 0` | Rechazar | 422 desde Pydantic |
| `AC > BAC` | Permitir | Es lo que EVM detecta como sobrecosto |

**Umbrales semafóricos** (configurables en `app/domain/status.py`):

| Rango | Estado | Color |
|---|---|---|
| índice ≥ 1.00 | Sano | verde |
| 0.90 ≤ índice < 1.00 | Atención | ámbar |
| índice < 0.90 | Crítico | rojo |
| índice null | Sin datos | slate |

### 2.7 Frontend

**Stack:** Vite + React + TypeScript + Tailwind CSS + shadcn/ui + TanStack Query + React Hook Form + Zod + Recharts + React Router v6 + sonner + lucide-react.

**Pantallas**:
1. **Lista de proyectos**: grid responsive de cards con nombre, # actividades, mini-KPIs (CPI, SPI, % avance promedio ponderado), color del estado peor.
2. **Detalle de proyecto**: header con acciones, fila de KPI cards (PV, EV, AC, EAC, badges CPI/SPI), gráfica `EvmBarChart` (PV/EV/AC por actividad), tabla de actividades con indicadores y acciones inline, borde izquierdo de cada fila según peor índice.
3. **Modal de actividad**: crear/editar comparten modal con validación Zod en vivo. Sidebar opcional con preview EVM (mejora del día 3).
4. **Estados vacíos**: sin proyectos, sin actividades, error de red — cada uno con CTA.

**Patrones de UX**:
- Loading skeletons (no spinners).
- Optimistic updates en eliminar.
- Toasts no intrusivos para feedback.
- Modo oscuro toggle persistido.
- Atajos: `Esc` cierra modales, `Enter` envía formularios.
- Accesibilidad: shadcn da semántica + foco; contraste verificado.

### 2.8 Manejo de errores

**Backend**:
- `domain/` lanza excepciones de dominio si los inputs son inválidos (defensa en profundidad — Pydantic debería capturarlo antes).
- `services/` capturan, hacen `rollback`, re-lanzan o traducen a `NotFoundError`, etc.
- `api/v1/` no captura nada — handlers globales en `app/core/exceptions.py` mapean a códigos HTTP.

| Código | Cuándo |
|---|---|
| `200 OK` | GET, PATCH, DELETE exitosos |
| `201 Created` | POST exitoso |
| `404 Not Found` | UUID no existe |
| `422 Unprocessable Entity` | Validación Pydantic |
| `500 Internal Server Error` | Captura genérica con logging |

**Frontend**:
- Errores de red → toast con reintento.
- 404 → redirect con toast.
- 422 → mensajes inline en form (Pydantic error → Zod field).
- 500 → toast genérico + console.

---

## 3. Plan de ejecución

Aproximación lineal por capas. Cada día cierra con commits mergeados a `develop` vía PR.

| Día | Fecha | Foco | Branches feature | Gate al cierre |
|---|---|---|---|---|
| 1 | 2026-05-27 mié | Setup Docker base + Gitflow + skeletons + aprender EVM | `feature/docker-compose-base`, `feature/backend-skeleton`, `feature/frontend-skeleton` | `docker compose up` levanta 3 servicios; `/health` responde; explico las 8 fórmulas sin notas |
| 2 | 2026-05-28 jue | `domain/` EVM (TDD) + services con Protocol + SonarQube | `feature/data-model`, `feature/evm-domain`, `feature/services-and-repositories`, `feature/sonarqube-integration` | Cobertura `domain/` ≥95%, `services/` ≥85%; SonarQube Quality Gate verde |
| 3 | 2026-05-29 vie | API REST + Swagger + tests por endpoint | `feature/api-schemas`, `feature/api-routes`, `feature/api-tests`, `feature/openapi-polish` | Swagger en `/api-docs`; CRUD completo vía API; suite tests <5s |
| 3 (cierre) | 2026-05-29 vie | **Decisión de mejoras** | — | Elegir 0–3 mejoras del catálogo según tiempo |
| 4 | 2026-05-30 sáb | Frontend completo con UX + responsive + dark mode | `feature/api-client`, `feature/layout`, `feature/projects-list`, `feature/project-detail`, `feature/activity-modal`, `feature/responsive-polish` | Demo end-to-end; legible en móvil; dark mode persiste |
| 5 | 2026-05-31 dom | Seed + README + `AI_PROCESS.md` + video | `feature/seed-data`, `feature/readme`, `feature/ai-process-doc`, `release/1.0.0` | Tag `v1.0.0`; video ≤10 min subido; los 3 entregables completos |
| 6 | 2026-06-01 lun | **Buffer** — solo si necesario | — | Política: si todo está listo el 31 a las 23:00, no tocar |

---

## 4. Gates de calidad

Aplican a cada PR a `develop`.

| Gate | Comando | Umbral |
|---|---|---|
| Linter backend | `ruff check . && black --check .` | sin warnings |
| Type-check backend | `mypy app/` | sin errores |
| Linter frontend | `eslint src/ && tsc --noEmit` | sin errores |
| Tests backend | `pytest --cov-fail-under` | `domain/` ≥95%, `services/` ≥85%, total ≥80% |
| Tests integración | `pytest tests/integration` | <5s, 1 caso feliz + 1 error por endpoint |
| SonarQube (al cierre día 2 + antes de release) | `docker compose --profile quality run --rm sonar-scanner` o vía skill `sonarqube:sonar-integrate` + `sonar-quality-gate` | Coverage ≥80%, Bugs=0, Vulnerabilities=0, Code Smells <10, Maintainability A |
| Commit hygiene | hook `commit-msg` | rechaza `Co-Authored-By: Claude` |
| Gitflow | revisión manual | sin commits directos a `main`/`develop` |

---

## 5. Comandos clave

```bash
# Levantar todo (BD se auto-inicializa)
docker compose up

# Tests dentro del contenedor
docker compose exec api pytest

# Tests fuera de Docker (más rápido durante desarrollo)
cd api && pytest

# SonarQube (perfil quality) — opción Docker
docker compose --profile quality up -d sonarqube
docker compose --profile quality run --rm sonar-scanner

# SonarQube vía skill instalada (sonarqube v2.1.0)
# Setup inicial (instala CLI + MCP server + hooks):
#   Skill: sonarqube:sonar-integrate
# Verificar Quality Gate después de un scan:
#   Skill: sonarqube:sonar-quality-gate
# Otras útiles: sonar-coverage, sonar-list-issues, sonar-fix-issue, sonar-duplication

# Migraciones manuales (idempotentes)
docker compose exec api alembic upgrade head

# Seed manual
docker compose run --rm seed
```

---

## 6. Riesgos y mitigaciones

| # | Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|---|
| R1 | N+1 al cargar proyecto con actividades para EVM | Alta | Medio | `selectinload(Project.activities)` en repo |
| R2 | Capas anémicas | Media | Bajo | Aceptable si `domain/` mantiene responsabilidad |
| R3 | Errores de coma flotante en EVM | Alta sin mitigación | Alto | `NUMERIC`/`Decimal` ([ADR-0002](../../adr/0002-decimal-no-float.md)) |
| R4 | Commits con `Co-Authored-By: Claude` | Media | Medio | Triple defensa: settings + `.gitmessage` + hook |
| R5 | `AI_PROCESS.md` genérico post-hoc | Alta sin mitigación | Alto | Disciplina diaria, prompts pegados el mismo día |
| R6 | Día 4 (frontend) se desborda | Media | Alto | Core UX primera mitad; descartar primero animaciones, después dark mode |
| R7 | SonarQube no levanta (necesita ~2GB RAM) | Baja | Bajo | Perfil `quality`; fallback `ruff`+cobertura local |
| R8 | Algún endpoint sin test de integración | Media | Alto | Lista cerrada en §2.5; CI check |
| R9 | Video se siente leído | Media | Alto | Plan en bullets, ensayo previo, sin edición |
| R10 | Mejoras del día 3 comprometen el núcleo | Media | Alto | Solo si núcleo cerrado + día 4 mantenible |

---

## 7. Criterios de aceptación de la entrega

Al cierre del día 5, el evaluador puede:

- [ ] Clonar el repo público.
- [ ] Ejecutar `docker compose up` y ver el sistema funcionando con datos demo (proyecto + 3 actividades sembradas).
- [ ] Abrir `http://localhost:5173` y navegar lista → detalle → modal CRUD.
- [ ] Abrir `http://localhost:8000/api-docs` y explorar OpenAPI.
- [ ] Ejecutar `pytest` localmente y ver cobertura ≥80%.
- [ ] Ejecutar SonarQube (`docker compose --profile quality up`) y ver Quality Gate verde.
- [ ] Leer `git log` con commits descriptivos en imperativo, **sin** `Co-Authored-By: Claude`.
- [ ] Ver ramas: `main` (con tag `v1.0.0`), `develop`, múltiples `feature/*` cerradas, `release/1.0.0`.
- [ ] Leer `AI_PROCESS.md` con prompts textuales día a día, dos decisiones donde no seguí a la IA, decisión arquitectónica propia y reflexión final concreta.
- [ ] Ver el video (≤10 min) con explicación de EVM sin lectura, arquitectura, decisión difícil, demo, recorrido por `AI_PROCESS.md`.

---

## 8. Referencias

- [docs/README.md](../../README.md) — índice de la documentación.
- [docs/01-analisis-prueba.md](../../01-analisis-prueba.md) — análisis del enunciado.
- [docs/02-conceptos-evm.md](../../02-conceptos-evm.md) — referencia técnica de fórmulas.
- [docs/03-arquitectura.md](../../03-arquitectura.md) — diseño detallado del sistema.
- [docs/04-plan-implementacion.md](../../04-plan-implementacion.md) — plan día por día.
- [docs/05-estandares-calidad.md](../../05-estandares-calidad.md) — SonarQube, tests, gitflow.
- [docs/06-entregables-checklist.md](../../06-entregables-checklist.md) — checklist de los 3 entregables.
- [docs/07-evm-guia-lectura.md](../../07-evm-guia-lectura.md) — guía de lectura EVM + catálogo de mejoras.
- [docs/08-plan-video.md](../../08-plan-video.md) — guion estructurado del video.
- [docs/09-docker-setup.md](../../09-docker-setup.md) — detalle del Docker Compose.
- [docs/10-estrategia-ai-process.md](../../10-estrategia-ai-process.md) — disciplina diaria para `AI_PROCESS.md`.
- [docs/adr/](../../adr/) — 5 Architecture Decision Records.
