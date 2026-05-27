# 4. Plan de implementación — 5 días calendario

> Fecha de inicio: **2026-05-27 (miércoles)** · Fecha de entrega objetivo: **2026-06-01 (lunes)**.

El plan se reordenó para reflejar tres prioridades del equipo:

1. **Frontend con UX/diseño/responsive** sólido (sube nota).
2. **SonarQube + cobertura** integrados desde el día 2.
3. **Docker como única forma de levantar el sistema**, con BD auto-inicializada.

## 4.1 Vista de calendario

| Día | Fecha | Hito | Entregable verificable al cierre |
|---|---|---|---|
| 1 | 2026-05-27 mié | Aprendizaje EVM + setup Docker + Gitflow | Repo con `main`/`develop`, `docker compose up` levanta Postgres + skeleton API + skeleton web. EVM entendido y escrito. |
| 2 | 2026-05-28 jue | Backend dominio + tests unitarios + SonarQube | EVM calculator 100% probado, SonarQube corriendo en Docker mostrando cobertura |
| 3 | 2026-05-29 vie | API REST completa + Swagger + tests endpoint | CRUD funcional, OpenAPI navegable, mínimo 1 test por endpoint |
| 4 | 2026-05-30 sáb | Frontend completo con UX cuidada y responsive | Dashboard navegable en desktop/tablet/móvil, gráficas, semáforo, modo oscuro |
| 5 | 2026-05-31 dom | Pulido + AI_PROCESS.md + grabación video | Tres entregables completos |
| Buffer | 2026-06-01 lun | Re-grabar / pulir si necesario | Entrega |

## 4.2 Día 1 — Aprendizaje EVM + andamiaje Docker + Gitflow

### Objetivos
- Entender EVM lo suficiente para explicarlo sin notas (ver [07-evm-guia-lectura.md](07-evm-guia-lectura.md)).
- Repo inicializado con Gitflow y commits **sin co-author de Claude**.
- `docker compose up` levanta Postgres + skeleton de API + skeleton de web.

### Tareas

1. **Aprender EVM** (3 h)
   - Leer [02-conceptos-evm.md](02-conceptos-evm.md) y [07-evm-guia-lectura.md](07-evm-guia-lectura.md).
   - Calcular a mano los 4 casos de la sección 2.8.
   - Anotar dudas y prompts a la IA en `AI_PROCESS.md` desde el primer minuto.

2. **Crear repo en GitHub** (30 min)
   - Repo público.
   - `main` y `develop` creadas; `main` protegida (require PR).
   - **Configurar `.gitconfig` local del proyecto sin co-author** (ver [05-estandares-calidad.md §5.4](05-estandares-calidad.md)).
   - `.gitignore` Python + Node.

3. **Docker Compose base** (2 h)
   - `docker-compose.yml` con servicios `db`, `api`, `web`, `seed` (one-shot).
   - Healthcheck en Postgres; `api` depende de `db` saludable.
   - `api` ejecuta `alembic upgrade head` en su entrypoint antes de arrancar.
   - Volumen nombrado para datos de Postgres.
   - Sin redes custom — red por defecto de compose.
   - Detalle completo en [09-docker-setup.md](09-docker-setup.md).
   - **Rama:** `feature/docker-compose-base`.

4. **Skeleton backend** (1.5 h)
   - `pyproject.toml`: FastAPI, SQLAlchemy 2.x, Alembic, Pydantic v2, pytest, pytest-cov, ruff, black.
   - Estructura de carpetas según [03-arquitectura.md §3.2](03-arquitectura.md).
   - Endpoint `/health` para probar el arranque.
   - **Rama:** `feature/backend-skeleton`.

5. **Skeleton frontend** (1.5 h)
   - `npm create vite@latest web -- --template react-ts`.
   - Instalar Tailwind, shadcn-cli (`npx shadcn@latest init`).
   - Instalar React Query, React Router, React Hook Form, Zod, Recharts, lucide-react, sonner.
   - Página inicial vacía con header y modo oscuro toggle (validar stack).
   - **Rama:** `feature/frontend-skeleton`.

### Commits ejemplo (sin co-author)
```
Initialize repository with main and develop branches
Add docker-compose with postgres api and web services
Configure postgres healthcheck and alembic auto-upgrade entrypoint
Bootstrap fastapi skeleton with health endpoint
Bootstrap react frontend with tailwind shadcn and react-query
```

### Cierre del día
- [ ] `docker compose up` levanta los 3 servicios sin error.
- [ ] `curl http://localhost:8000/health` → `{"status":"ok"}`.
- [ ] `http://localhost:5173` muestra el header con toggle de tema.
- [ ] PRs cerrados a `develop`: al menos 3.
- [ ] Puedo recitar las 8 fórmulas EVM y explicar la consolidación correctamente.

---

## 4.3 Día 2 — Lógica EVM + tests unitarios + SonarQube

### Objetivos
- `app/domain/evm.py` 100% testeado con casos felices y borde.
- SonarQube corriendo en Docker con scan ejecutado y reporte visible.
- Cobertura ≥95% en `app/domain/` y ≥85% en `app/services/`.

### Tareas

1. **Modelos SQLAlchemy + Alembic** (1 h)
   - `Project`, `Activity` según [03-arquitectura.md §3.3](03-arquitectura.md).
   - Migración `0001_initial_schema`.
   - **Rama:** `feature/data-model`.

2. **`app/domain/evm.py` y `app/domain/status.py` — TDD** (2.5 h)
   - Empezar por los tests (los 4 casos numéricos de [02-conceptos-evm.md §2.8](02-conceptos-evm.md) + casos borde).
   - Implementar `calculate(bac, planned_percent, actual_percent, actual_cost) -> EvmResult`.
   - Implementar `consolidate(activities) -> EvmResult` (agregar primero, dividir después — no promediar).
   - Definir enums `CostStatus`, `ScheduleStatus` con mensajes en `domain/status.py`.
   - **Regla:** `domain/` no importa nada del proyecto. Solo `decimal`, `enum`, `typing`, dataclasses.
   - **Rama:** `feature/evm-domain`.

3. **Tests unitarios masivos del dominio** (1.5 h)
   - `tests/unit/domain/test_evm.py` con `pytest.mark.parametrize` para tabla de casos.
   - Casos borde: AC=0, PV=0, sin actividades, AC>BAC, actual=100%, todos los cocientes que pueden explotar.
   - Cada test verifica **valores numéricos exactos** calculados a mano (`Decimal` exacto, sin `approx`), no "no es None".
   - Comentario por test explicando qué propiedad EVM verifica.

4. **Repositories (Protocol + impl) + Services** (1.5 h)
   - `repositories/protocols.py` con `ActivityRepository` y `ProjectRepository` como `Protocol`.
   - `repositories/sqlalchemy/` con implementaciones concretas. `selectinload` para evitar N+1 al cargar proyecto con actividades.
   - `ProjectService`, `ActivityService` orquestan repo (vía Protocol) + `domain.evm`. Manejan commit/rollback (ver [ADR-0005](adr/0005-transacciones-en-servicios.md)).
   - Tests unitarios de los services en `tests/unit/services/` con `InMemoryActivityRepository` que implementa el Protocol.
   - **Rama:** `feature/services-and-repositories`.

5. **SonarQube en Docker** (1.5 h)
   - Añadir servicio `sonarqube` al `docker-compose.yml` (perfil `quality` para que no levante por defecto).
   - Configurar `sonar-project.properties` en la raíz.
   - Generar reporte de cobertura: `pytest --cov=app --cov-report=xml`.
   - Ejecutar scan: `docker compose run sonar-scanner`.
   - Abrir `http://localhost:9000` y verificar análisis.
   - **Rama:** `feature/sonarqube-integration`.
   - Detalle en [09-docker-setup.md §SonarQube](09-docker-setup.md).

### Cierre del día
- [ ] `pytest --cov=app/domain --cov-fail-under=95` pasa.
- [ ] `pytest --cov=app/services --cov-fail-under=85` pasa.
- [ ] SonarQube muestra el proyecto con cobertura, bugs=0, code smells <5, security hotspots=0.
- [ ] PRs cerrados a `develop`: al menos 4.

---

## 4.4 Día 3 — API REST + Swagger + tests por endpoint

### Objetivos
- CRUD completo con códigos de error correctos.
- OpenAPI navegable y bien documentado.
- Un test de integración ligero por endpoint (TestClient + SQLite en memoria — milisegundos).

### Tareas

1. **Schemas Pydantic** (1 h)
   - `ProjectCreate`, `ProjectUpdate`, `ProjectResponse`.
   - `ActivityCreate`, `ActivityUpdate`, `ActivityResponse` (con bloque `evm`).
   - `EvmResult` schema.
   - Cada `Field(..., description=...)` poblado → mejora Swagger.
   - **Rama:** `feature/api-schemas`.

2. **Routers** (2 h)
   - `routes/projects.py`, `routes/activities.py` con los endpoints de [03-arquitectura.md §3.4](03-arquitectura.md).
   - Manejo de errores: 404 cuando no existe, 422 vía validación Pydantic.
   - Cada endpoint con `summary`, `description`, `responses={...}`.
   - **Rama:** `feature/api-routes`.

3. **Tests por endpoint** (2 h)
   - `tests/api/test_projects.py`, `tests/api/test_activities.py`.
   - TestClient de FastAPI + SQLite en memoria (fixture).
   - Por endpoint: caso feliz + caso 404 + caso 422.
   - Verifican **contrato de respuesta**: campos presentes, tipos correctos, valores EVM bien calculados.
   - **Rama:** `feature/api-tests`.

4. **Swagger UI + ReDoc** (30 min)
   - FastAPI los expone automáticamente, pero:
   - Configurar `/api-docs` como alias de `/docs`.
   - Title, description, version, contact.
   - Tag groups: `Projects`, `Activities`, `Health`.
   - **Rama:** `feature/openapi-polish`.

5. **Re-run SonarQube** (30 min)
   - Nuevo scan con el código más amplio.
   - Verificar que no hubo regresión en code smells.

### Cierre del día
- [ ] Crear proyecto + 3 actividades vía Swagger → ver indicadores correctos.
- [ ] `pytest` corre en <5 segundos (sin Docker, sin Postgres real).
- [ ] SonarQube sigue verde.
- [ ] PRs cerrados a `develop`: al menos 4.

---

## 4.5 Día 4 — Frontend completo con UX cuidada

### Objetivos
- Dashboard funcional, responsive, con buen diseño.
- UX fluida: validación en vivo, optimistic updates, feedback inmediato.
- Modo oscuro funcional.

### Tareas

1. **Cliente API tipado** (1 h)
   - Wrapper sobre `fetch` con tipos derivados de los schemas Pydantic.
   - Manejo unificado de errores → toasts.
   - **Rama:** `feature/api-client`.

2. **Layout base + navegación** (1 h)
   - Sidebar colapsable (responsive: drawer en móvil).
   - Header con logo placeholder, breadcrumbs, toggle tema.
   - React Router con `/projects` y `/projects/:id`.
   - **Rama:** `feature/layout`.

3. **Pantalla lista de proyectos** (2 h)
   - Grid responsive de cards (`grid-cols-1 md:grid-cols-2 lg:grid-cols-3`).
   - Card con nombre, # actividades, mini-KPIs, color del estado peor.
   - Botón "Nuevo proyecto" → modal con React Hook Form + Zod.
   - Empty state si no hay proyectos.
   - **Rama:** `feature/projects-list`.

4. **Pantalla detalle de proyecto** (3 h)
   - Header con nombre del proyecto, acciones (editar, eliminar).
   - Fila de KPI cards: PV, EV, AC, EAC, CPI badge, SPI badge.
   - Gráfica `EvmBarChart` (PV/EV/AC por actividad, agrupadas).
   - Tabla de actividades con todas las columnas + indicadores + acciones inline.
   - Color del borde izquierdo de cada fila según peor índice.
   - Empty state si no hay actividades.
   - **Rama:** `feature/project-detail`.

5. **Modal de actividad** (1.5 h)
   - Crear/editar comparten el modal.
   - Validación Zod en vivo (errores debajo de cada input).
   - **Sidebar de preview**: mientras escribes, muestra los indicadores EVM calculados en el cliente (replica la fórmula local — verifica consistencia con backend).
   - **Rama:** `feature/activity-modal`.

6. **Pulido visual + responsive QA** (1 h)
   - Probar en 3 anchos: 375px (móvil), 768px (tablet), 1280px (desktop).
   - Verificar contraste en modo oscuro.
   - Loading skeletons en lugar de spinners.
   - Animaciones de transición sutiles.
   - **Rama:** `feature/responsive-polish`.

### Cierre del día
- [ ] Crear proyecto + 3 actividades desde la UI sin tocar Swagger.
- [ ] La app es navegable y legible en móvil.
- [ ] Modo oscuro funciona y persiste.
- [ ] Eliminar una actividad es instantáneo (optimistic).

---

## 4.6 Día 5 — Seed, README, AI_PROCESS.md, video

### Objetivos
- Sistema 100% reproducible desde cero con `docker compose up`.
- Documentación de proceso honesta y rica.
- Video grabado, fluido, sin lectura.

### Tareas

1. **Seed automático en Docker** (1 h)
   - Servicio `seed` que inserta un proyecto demo con 3 actividades (sano, sobrecosto, atrasado).
   - Idempotente: si ya hay datos, no duplica.
   - **Rama:** `feature/seed-data`.

2. **README completo** (1.5 h)
   - Qué hace la app, screenshots, stack, requisitos.
   - Comando único: `docker compose up`.
   - Cómo correr tests sin Docker (para velocidad).
   - Cómo abrir SonarQube y ver el reporte.
   - Estructura del repo.
   - **Rama:** `feature/readme`.

3. **Consolidar `AI_PROCESS.md`** (2–3 h)
   - Reordenar prompts cronológicamente (deberían venir ya pegados día a día — ver [10-estrategia-ai-process.md](10-estrategia-ai-process.md)).
   - Las 6 secciones obligatorias del PDF, completas.
   - Dos decisiones donde no seguí a la IA + decisión arquitectónica propia.
   - Reflexión final honesta.
   - **Rama:** `feature/ai-process-doc`.

4. **Preparar guion del video** (1 h)
   - Releer [08-plan-video.md](08-plan-video.md), ajustar a lo que de hecho construí.
   - Hacer 1 ensayo completo sin grabar.

5. **Grabar video** (1.5–2 h con re-takes)
   - Una sola toma fluida, sin edición elaborada.
   - Si me trabo, repetir el segmento (no editar).
   - Subir a Loom (no listado) o YouTube (no listado).

6. **Rama `release/1.0.0`** (30 min)
   - Desde `develop`, bump de versión.
   - PR a `main` + tag `v1.0.0`.
   - Back-merge a `develop`.

### Cierre del día
- [ ] Clonar el repo en otra carpeta, `docker compose up`, ver app funcionando con datos demo.
- [ ] `AI_PROCESS.md` legible, honesto, con prompts textuales.
- [ ] Video de ≤10 min disponible por link público.

---

## 4.7 Día 6 (lunes 2026-06-01) — Buffer

Reservado para:
- Re-grabar video si quedé inconforme.
- Corregir cosa del README con ojos frescos.
- Responder preguntas del equipo evaluador.

**Política:** si todo está listo el 31 a las 23:00, **no toco nada el 1**. Cambios de último minuto introducen bugs.

## 4.8 Estrategia de ramas (Gitflow)

```
main                    ●────────────────────────────────●
                         \                              /
develop                   ●──●──●──●──●──●──●──●──●──●─●
                              \  \  \  \  \  \  \  \  \
feature/docker-compose-base   ●─┘  │  │  │  │  │  │  │  │
feature/backend-skeleton        ●──┘  │  │  │  │  │  │  │
feature/frontend-skeleton          ●──┘  │  │  │  │  │  │
feature/data-model                    ●──┘  │  │  │  │  │
feature/evm-calculator                   ●──┘  │  │  │  │
feature/services-layer                      ●──┘  │  │  │
feature/sonarqube-integration                  ●──┘  │  │
feature/api-routes                                ●──┘  │
... (más features) ...                                 │
                                                       │
release/1.0.0                                          ●─●
```

Reglas no negociables:
- **Cero commits directos a `main` o `develop`**.
- **Cada feature → PR a `develop`** (aunque trabaje solo).
- **Commits sin `Co-Authored-By: Claude`** — esto se configura una vez (ver [05-estandares-calidad.md §5.4](05-estandares-calidad.md)).
- **Squash desactivado** en los merges — quiero que el evaluador vea commits granulares.
- **Borrar la rama feature tras el merge**.
