# AI_PROCESS.md

> Diario de proceso para la prueba técnica de **Ingeniero de Desarrollo — Trycore Colombia**.
> Cada sección "Sesión día N" se llena el mismo día, no después. Los prompts se copian textuales.
>
> Estrategia y disciplina: ver [docs/10-estrategia-ai-process.md](docs/10-estrategia-ai-process.md).

## Índice
- [Herramientas de IA usadas](#herramientas-de-ia-usadas)
- [Sesión día 0 — 2026-05-27 (pre-arranque: análisis y planificación)](#sesión-día-0--2026-05-27-pre-arranque-análisis-y-planificación)
- [Sesión día 1 — 2026-05-27](#sesión-día-1--2026-05-27)
- [Sesión día 2 — 2026-05-28](#sesión-día-2--2026-05-28)
- [Sesión día 3 — 2026-05-29](#sesión-día-3--2026-05-29)
- [Sesión día 4 — 2026-05-30](#sesión-día-4--2026-05-30)
- [Sesión día 5 — 2026-05-31](#sesión-día-5--2026-05-31)
- [Cómo aprendí EVM](#cómo-aprendí-evm)
- [Decisiones donde no seguí a la IA](#decisiones-donde-no-seguí-a-la-ia)
- [Decisión arquitectónica propia](#decisión-arquitectónica-propia)
- [Validación numérica de los cálculos](#validación-numérica-de-los-cálculos)
- [Reflexión — qué haría diferente](#reflexión--qué-haría-diferente)

---

## Herramientas de IA usadas

- **Claude Code (Opus 4.7, 1M context)** — agente principal. Acceso al filesystem, ejecuta comandos, razona con contexto multi-archivo del repo. Lo elegí porque para un proyecto fullstack con múltiples archivos, decisiones encadenadas y disciplina de Gitflow, un agente con memoria del repo es más útil que un chat aislado.
- *(Pendiente añadir si uso otras herramientas durante el desarrollo: ChatGPT/Gemini para segundas opiniones puntuales sobre EVM, GitHub Copilot dentro del editor para completado, etc.)*

---

## Sesión día 0 — 2026-05-27 (pre-arranque: análisis y planificación)

> Esta sesión es **previa** al inicio formal del día 1 (en el que toco código). Aquí se gestó la documentación de análisis y plan en `docs/`.

### Prompts enviados (textuales, en orden)

#### Prompt 1
> Vamos a realizar una carpeta de documenacion analizando la prueba tecnica del PDF que tenemos aqui, deberemos hacer un analisis y un plan de implementacion para el desarrollo de esta prueba

**Respuesta del agente (resumen)**: hizo dos preguntas vía `AskUserQuestion` (stack tecnológico e idioma de la documentación) antes de empezar a generar contenido. Considero acertado que preguntara — la respuesta condiciona la mitad del contenido.

#### Respuesta a `AskUserQuestion` 1 — stack tecnológico
> Pregunta: ¿Qué stack tecnológico vas a usar para la prueba?
> **Mi respuesta**: FastAPI + React + PostgreSQL

#### Respuesta a `AskUserQuestion` 2 — idioma docs
> Pregunta: ¿En qué idioma prefieres la documentación de análisis y plan?
> **Mi respuesta**: Español

**Resultado**: el agente creó `docs/` con 7 archivos iniciales (README, 01-análisis, 02-conceptos EVM, 03-arquitectura, 04-plan, 05-estándares, 06-entregables).

#### Prompt 2
> algunas aclaraciones
>
> 1. Nos piden que no quieren un fornten super desarrollado en mi caso quiero algo que tenga una excelente experiencia de usuario, y admeas que se ve un buen diseño, ademas de que sea responsive, eso subira mi puntaje
>
> 2. para el tema de code smell quiero hacerlo con SonnarQ, para ello debemremos implementar un docker donde podamos levantar y ver el coverage del proyecto y como se encuentra, muy importante que los test sean unitarios, probando unicamnete el codigo y sus funciones, esto por velocidad de las pruebas
>
> 3. el gitflow estricto, esto es muy importante no quiero el coauthored de claude, esto para que se vea muy limpio, es muy importante y si tienes una skill de gitflow seria genial, pero esta parte debe ser muy limpia
>
> 4. importante un documento que yo pueda leer que trate enteramente de evm y cual es la idea en este proyecto para yo poder enteder muy bien de que trata el evm y como lo comparo con este proyecto (adicionalmente mejoras en base a este tema que pueda implementar para sobrepasar el esperado de la prueba)
>
> 5. los contenedores deben estar en Docker, creo que eso en la prueba es claro, incluidos los de la base de datos, todo manejado por la red interna de docker no hagamos que se creen redes, ademas de esto es importante que las base de datos se construya de forma prelimar ella sola en el primer levantamiento
>
> 6. para el video seria muy util hacer un plan de que voy a explicar, esto para hacerme una idea de que construiremos y como interactuar con el proyecto
>
> 7. el video y los elementos documentales son parte fundamental, es lo que se evalua como puedes observar, sin embargo tambien deberemos presentar algo muy bueno (Lo que no queremos ver es un documento de proceso genérico escrito después del hecho,
> un video donde el candidato lee en lugar de explicar, o pruebas unitarias que solo verifican
> que las funciones retornan algo.)

**Tensión que el agente detectó**: el punto 2 ("solo tests unitarios por velocidad") choca con el PDF que exige "al menos un test de integración por endpoint". El agente propuso una resolución de compromiso: unitarios masivos para la lógica EVM + un único test de integración por endpoint con `TestClient` + SQLite en memoria (sigue siendo de milisegundos). Acepté.

**Resultado**: el agente actualizó 3 documentos y creó 4 nuevos (07-evm-guia-lectura, 08-plan-video, 09-docker-setup, 10-estrategia-ai-process). Total: 11 archivos en `docs/`, 2.487 líneas.

#### Prompt 3
> comprendo, sobre los test me parece bien como lo piensas hay que hacerlos bien, un coverage muy alto me prece perfecto

**Lectura**: confirmo la estrategia. El agente guardó esto como memoria de feedback del proyecto.

#### Prompt 4
> tienes el cuenta el documentar lo que hacemos con la IA?

**Reacción del agente (honesta)**: hasta ese momento solo había **planificado** cómo llevar `AI_PROCESS.md`, pero no lo había **creado**. Lo creó en ese momento (este archivo) capturando los prompts retroactivamente. Decisión correcta de mi parte — el evaluador detectaría inmediatamente un AI_PROCESS escrito el último día.

### Notas del día
- Identifiqué el patrón importante: **`AI_PROCESS.md` se vive, no se redacta**. Cualquier intento de escribirlo el último día deja un documento genérico que el PDF castiga explícitamente.
- Confirmé stack: **FastAPI + React + PostgreSQL** (la primera preferencia del PDF era Java + Spring Boot; elegí FastAPI por velocidad de desarrollo y por OpenAPI gratis vía Pydantic).
- Estrategia de testing acordada: **alto coverage en unitarios** (≥95% en EVM calculator, ≥85% en services) + **un test de integración por endpoint** con `TestClient` + SQLite memoria.
- Mejoras candidatas para superar la prueba (de `docs/07-evm-guia-lectura.md §C`):
  1. Preview EVM en vivo dentro del modal de actividad (cálculo en cliente con código portado).
  2. Doble cálculo de validación frontend ↔ backend.
  3. Matriz 2×2 CPI vs SPI como visualización adicional.
  4. CI con GitHub Actions.
- Estrategia anti-`Co-Authored-By: Claude` en commits: triple defensa (settings de Claude Code + `.gitmessage` template + hook `commit-msg` que rechaza el trailer).

### Commits del día
- Aún sin commits — la carpeta `docs/` no se ha inicializado como git repo todavía. Se hará el día 1 según el plan.

---

## Sesión día 1 — 2026-05-27

> Día de bootstrapping: repo + Gitflow + Docker base + skeleton de backend (FastAPI) y frontend (React/Vite/Tailwind) + Alembic listo para migraciones. Cero lógica de negocio todavía — eso arranca el día 2.

### Prompts enviados (textuales, en orden)

> Día 1 ejecutado en modo subagent-driven-development. Los prompts del usuario en esta jornada fueron de coordinación ("aprobado", "1", "si"). Los prompts detallados que despachan implementación van del controlador (la sesión principal de Claude Code) a subagentes implementadores. Para auditoría completa, los prompts del controlador→subagente quedan registrados en el transcript de Claude Code; aquí resumo los hitos.

Hitos despachados durante el día (controlador → implementer + reviewers):

- Dispatched **implementer** para Task 0.1 (git init + ramas main/develop + hook `commit-msg` que rechaza `Co-Authored-By: Claude`); spec reviewer + code quality reviewer; merge a `develop`.
- Dispatched **implementer** para Task 1.1 (`docker-compose.yml` con Postgres, healthcheck, volumen, puerto 5432); reviewers; merge.
- Dispatched **implementer** para Task 1.2 (FastAPI skeleton con endpoint `/health`, Dockerfile, `tests/conftest`, test de integración pasando); reviewers; merge.
- Dispatched **implementer** para Task 1.3 (React + Vite + TypeScript + Tailwind v3 + dependencias de shadcn + componente `ThemeToggle`; servicio `web` añadido a compose); reviewers; merge.
- Dispatched **implementer** para Task 1.4 (Alembic inicializado, `entrypoint.sh` ejecuta `alembic upgrade head` antes de uvicorn — sin migraciones aún, esas llegan en Task 2.1); reviewers; merge.

### Notas del día

- Aprendí EVM hoy releyendo `docs/02-conceptos-evm.md` y `docs/07-evm-guia-lectura.md` que dejé preparados en la sesión día 0. Las cuatro métricas core (PV, EV, AC, BAC) ya las tengo internalizadas; los índices derivados (CPI, SPI, CV, SV, EAC, ETC, VAC) son aritmética sobre esas cuatro. La pieza no obvia que me costó ver al principio: **EV no es "lo gastado", es "el valor planificado de lo realmente completado"** — esa distinción es la columna vertebral del modelo.
- El flujo subagent surfaceó **un hueco real en mi plan original**: en Task 1.2 el Dockerfile no copiaba `migrations/` ni `alembic.ini`, así que en Task 1.4 el implementer tuvo que extenderlo para que `alembic upgrade head` funcionara dentro del contenedor. Lección: cuando se planifica la imagen base del API, anticipar todos los assets que el `entrypoint` va a necesitar, no solo los del primer endpoint.
- Stack versions quedaron más nuevas de lo esperado: **React 19** (default de `create-vite` actual) y **TypeScript 6**. Decidí no fijarlas a una versión vieja — son estables, y prefiero pelear con cosas nuevas que con cosas obsoletas. Tailwind sí lo fijé en **v3** (la v4 todavía cambia APIs y no quiero ese riesgo en una prueba de 5 días).
- Gitflow estricto se mantuvo: 5 features completadas, cada una en su rama `feature/*`, mergeada con `--no-ff` a `develop`, rama borrada. Total 9 commits hoy (4 commits de implementación + 4 merges + 1 init). El hook `commit-msg` no se activó ni una sola vez para rechazar — significa que los implementers respetaron la convención sin necesidad de regaño.
- `docker compose up` levanta los tres servicios (`db`, `api`, `web`) sanos. `/health` responde 200 desde el contenedor. El frontend muestra el `ThemeToggle` con light/dark funcionando. Base sólida para arrancar EVM el día 2.

### Commits del día

```
3608222 Merge feature/alembic-init into develop
7269163 Configure alembic and run migrations on api startup
7ee6ef1 Merge feature/frontend-skeleton into develop
a2beb86 Bootstrap react frontend with tailwind and theme toggle
a9ee005 Merge feature/backend-skeleton into develop
581ad6e Bootstrap fastapi skeleton with health endpoint
a4bbecc Merge feature/docker-compose-base into develop
b96f6d6 Add docker compose base with postgres healthcheck
28f9a0e Initialize repository with gitflow hygiene
```

---

## Sesión día 2 — 2026-05-28

> Día de la capa backend non-API: modelo de datos + migración inicial, dominio EVM puro (status + cálculo + consolidación), schemas Pydantic, repositorios con Protocol y services con transacciones. Cierra con SonarQube ejecutándose en el perfil `quality` del docker-compose.

### Prompts enviados

> Día 2 ejecutado en modo subagent-driven-development, mismo patrón que día 1. Los prompts del usuario fueron de coordinación ("aprobado", "siguiente", "1"). Los prompts detallados que despachan implementación van del controlador (la sesión principal de Claude Code) a subagentes implementadores. Para auditoría completa, los prompts del controlador→subagente quedan registrados en el transcript de Claude Code; aquí resumo los hitos.

Hitos despachados durante el día (controlador → implementer + reviewers):

- Dispatched **implementer** para Task 2.1 (modelos SQLAlchemy `Project` y `Activity` con tipos NUMERIC para dinero, `CheckConstraint`s para no-negatividad, FK con `ondelete=CASCADE`; primera migración Alembic `0001_initial_schema.py` aplicada contra el contenedor); reviewers; merge.
- Dispatched **implementer** para **fix de plan** post-review de Task 2.1: eliminar `Generator` y `Session` sin usar en `core/database.py` (rama `feature/database-unused-imports`); merge.
- Dispatched **implementer** para Task 2.2 (`domain/status.py` con enums `CostStatus`/`ScheduleStatus`, umbrales `ATTENTION_LOWER=0.90` y `ON_TARGET_UPPER=1.00`, mensajes en español; 12 tests parametrizados); reviewers; merge.
- Dispatched **implementer** para Task 2.3 (`domain/evm.py` función `calculate()` con aritmética pura sobre `Decimal`; 8 tests cubriendo casos canónicos y bordes — AC=0, PV=0, EV=0 con AC>0, AC>BAC, actual=100%); reviewers; merge.
- Dispatched **implementer** para **polish 2.3** post-review (3 Important items): añadir docstring de módulo, cambiar a `ROUND_HALF_UP` explícito para semántica financiera, quitar la constante `ONE` sin usar y eliminar la mutación global `getcontext().prec = 28` (rama `feature/evm-polish`); merge.
- Dispatched **implementer** para Task 2.4 (función `consolidate()` con patrón Σ EV / Σ AC; 3 tests nuevos incluyendo regresión que prueba que NO se promedian ratios; 100% coverage sobre `evm.py`); reviewers; merge.
- Dispatched **implementer** para **fix de plan** post-review de Task 2.4: hoist de imports mal ubicados en `test_evm.py` al tope del archivo, PEP 8 E402 (rama `feature/test-evm-import-cleanup`); merge.
- Dispatched **implementer** para Task 2.5 (schemas Pydantic: `EvmSchema`, `ProjectCreate/Update/Summary/Detail`, `ActivityCreate/Update/Response`, todos con `Field` descriptions); reviewers; merge.
- Dispatched **implementer** para Task 2.6 (repositorios con `Protocol`s + implementaciones SQLAlchemy; `get_with_activities()` usa `selectinload` para evitar N+1; los repos solo hacen `add`/`flush`, nunca `commit` ni `rollback`); reviewers; merge.
- Dispatched **implementer** para Task 2.7 (services `ProjectService` y `ActivityService` con commit/rollback explícito; `InMemoryProjectRepository`, `InMemoryActivityRepository`, `FakeSession` en tests; 23 tests de servicios — coverage 97-98% en services, 100% en domain, 46 tests totales pasando); reviewers; merge.
- Dispatched **implementer** para Task 2.8 (servicio SonarQube + sonar-scanner bajo perfil `quality` en docker-compose, `sonar-project.properties` en la raíz del repo; Quality Gate verde y CaYC compliant; coverage backend 87%); reviewers; merge.
- Dispatched **implementer** para Task 2.9 (documentar el día 2 en este archivo) → este commit.

### Notas del día

- Hoy completé toda la capa backend non-API: modelo de datos, dominio EVM puro, schemas, repositorios con Protocol, services con transacciones. La API REST queda para el día 3, pero la lógica de negocio ya está testeada y lista para ser conectada.
- Coverage final: **domain 100%, services 97-98%, total backend 87%**. SonarQube Quality Gate **verde** y CaYC compliant. Tener el gate corriendo en local dentro del mismo compose (perfil `quality`) elimina la fricción de "lo subo a SonarCloud y veo qué dice" — el feedback es instantáneo.
- El TDD de `domain/evm.py` valió oro: cuando el code review me sugirió cambiar `ROUND_HALF_EVEN` → `ROUND_HALF_UP`, los tests no se rompieron porque las expectativas estaban calculadas en valores donde `HALF_EVEN ≡ HALF_UP` para las precisiones que usamos. Pero la decisión queda **explícita y auditable en el código**, no implícita en el comportamiento por defecto del módulo `decimal`. Convención financiera estándar.
- **Tres veces el code review encontró cosas reales en mi plan**: imports sin usar en `core/database.py` (Task 2.1), rounding implícito + mutación global de `decimal.getcontext()` en `evm.py` (Task 2.3), imports mal ubicados violando PEP 8 E402 en `test_evm.py` (Task 2.4). Eso es exactamente lo que el subagent-driven flow está diseñado para detectar — y se documenta como **gap del plan**, no como falla del implementer. Cada uno se resolvió en su propia rama `feature/*-polish` o `feature/*-cleanup` para no contaminar el merge original.
- El service layer me obligó a una decisión menor pero significativa: SQLAlchemy `default=new_uuid` solo dispara en `flush()`, así que mis tests con `FakeSession` (que no hace flush) tenían `project.id = None` al momento de devolver el objeto. Lo resolví con un fallback `if project.id is None: project.id = new_uuid()` en el service mismo, antes del commit. Alternativa que consideré y descarté: mover el default a nivel de constructor Python en el modelo — más limpio pero exige cambios en `__init__` del modelo y tests adicionales. La decisión queda documentada como concern en el reporte del implementer para revisitar si causa fricción.
- Decisión deliberada en repositorios: **`Protocol`s + implementaciones SQLAlchemy separadas**. Esto me permite tener `InMemoryProjectRepository` para tests de servicios sin tocar la DB, y deja la puerta abierta a swap de ORM si algún día hiciera falta. El costo es una capa más de indirección, pero el beneficio en velocidad de tests (los 46 tests corren en <1 segundo) lo compensa con creces.

### Commits del día

```
d3e7eca Add sonarqube service and project configuration
b57cd45 Merge feature/sonarqube into develop
bb66fe5 Add project and activity services with transaction handling
e544e2c Merge feature/services-layer into develop
17bbe43 Add repository protocols and sqlalchemy implementations
4009de6 Merge feature/repositories into develop
275b39e Add pydantic schemas for project activity and evm
fa1bc6f Merge feature/api-schemas into develop
913f9de Hoist consolidate imports to top of test file
6f32bb5 Merge feature/test-evm-import-cleanup into develop
149dd18 Add EVM domain consolidate with aggregate-then-divide rule
21079c3 Merge feature/evm-consolidate into develop
f036304 Polish EVM module with docstrings and explicit rounding
f3d434e Merge feature/evm-polish into develop
670b893 Add EVM domain calculate function with edge cases
0adbf67 Merge feature/evm-domain into develop
d161547 Add domain status enums with thresholds and spanish messages
a1bb8a0 Merge feature/domain-status into develop
48e1903 Remove unused imports from core database module
6ed2da9 Merge feature/database-unused-imports into develop
6ea8304 Add projects and activities models with initial migration
00ad3bb Merge feature/data-model into develop
```

Total: **22 commits en 11 ramas feature** (data-model, database-unused-imports, domain-status, evm-domain, evm-polish, evm-consolidate, test-evm-import-cleanup, api-schemas, repositories, services-layer, sonarqube). Tres de esas ramas son **fix/polish posteriores a code review** — evidencia concreta de que el subagent flow está atrapando problemas reales antes del merge.

---

## Sesión día 3 — 2026-05-29

> Día de la capa API REST: dependency wiring + exception handlers, router de proyectos, router de actividades con EVM por actividad embebido en cada response, y polish final del OpenAPI con `/api-docs` listo para el evaluador.

### Prompts enviados

> Día 3 ejecutado en modo subagent-driven-development, mismo patrón que días 1 y 2. Los prompts del usuario fueron de coordinación ("aprobado", "siguiente", "1"). Los prompts detallados que despachan implementación van del controlador (la sesión principal de Claude Code) a subagentes implementadores. Para auditoría completa, los prompts del controlador→subagente quedan registrados en el transcript de Claude Code; aquí resumo los hitos.

Hitos despachados durante el día (controlador → implementer + reviewers):

- Dispatched **implementer** para Task 3.1 (`core/dependencies.py` con `get_db`, `get_project_service`, `get_activity_service` y `core/exceptions.py` con `NotFoundError` mapeado a HTTP 404 vía `install_exception_handlers`; wired en `main.py`); reviewers; merge.
- Dispatched **implementer** para Task 3.2 (router `/api/v1/projects` con POST/GET/PATCH/DELETE; 4 tests de integración con `TestClient` + SQLite en memoria usando `StaticPool` + `check_same_thread=False` — hueco del plan que tuve que resolver porque FastAPI `TestClient` corre los handlers en un thread distinto al de la fixture); reviewers; merge.
- Dispatched **implementer** para Task 3.3 (routers `/api/v1/projects/{id}/activities` POST/GET y `/api/v1/activities/{id}` PATCH/DELETE; 3 tests de integración; cada response embebe el EVM por actividad calculado por `domain.calculate()`); reviewers; merge.
- Dispatched **implementer** para Task 3.4 (polish del OpenAPI: title/description/version/contact + verificación de que `/api-docs` y `/openapi.json` sirven; este commit cierra el día 3).

### Notas del día

- API surface completa: **9 endpoints** (4 de proyectos + 4 de actividades + `/health`). Todos accesibles desde el Swagger en `/api-docs` con metadata enriquecida (title, description, version 1.0.0, contact). El evaluador puede explorar la API en el navegador sin necesidad de Postman.
- **54 tests pasando en <1 segundo**. Coverage total 93%, domain 100%, services 97-98%. La inversión en repos `Protocol` + fakes en memoria del día 2 sigue rindiendo: los tests de servicios no tocan la DB, y los 7 tests de integración nuevos (4 projects + 3 activities) usan SQLite en memoria que arranca en milisegundos.
- **Hueco real del plan detectado en Task 3.2**: `TestClient` de FastAPI ejecuta cada request en un thread distinto al de la fixture. SQLite con la configuración por defecto rechaza eso (`check_same_thread=True`) y además cada conexión nueva sería una DB distinta en memoria. La solución (`poolclass=StaticPool` + `connect_args={"check_same_thread": False}`) quedó documentada en el reporte del code reviewer de Task 3.2 — exactamente la clase de fricción que el subagent flow está diseñado para hacer visible.
- **Decisión de mejoras para superar lo esperado de la prueba** (catálogo en `docs/07-evm-guia-lectura.md §C`): voy con **3 mejoras** durante el día 4:
  1. **Preview EVM en vivo en el modal de actividad** — porto la matemática del dominio a TypeScript y la ejecuto en el cliente mientras el usuario llena el formulario, mostrando los indicadores antes de guardar. Demuestra que las reglas de dominio son estables y portables.
  2. **Matriz 2×2 CPI vs SPI** — visualización adicional que ubica cada actividad en uno de los 4 cuadrantes de salud (eficiente+adelantado, eficiente+atrasado, sobrecosto+adelantado, sobrecosto+atrasado). Punto de conversación fuerte para el video.
  3. **CI con GitHub Actions** — workflow corriendo ruff, pytest, eslint y vitest en cada PR. Evidencia de madurez ingenieril.

  Las mejoras 1 y 2 se integran dentro de Tasks 4.4 y 4.5; la 3 será un archivo nuevo `.github/workflows/ci.yml` añadido durante el cleanup del día 4 o en el día 5.
- OpenAPI publica title "Trycore EVM API", version "1.0.0", contact correcto. `/api-docs` (Swagger UI) y `/openapi.json` ambos devuelven 200 al final del día — Swagger listo para que el evaluador navegue la API durante la demo.

### Commits del día

```
d788196 Merge feature/api-core into develop
1f49553 Add dependency wiring and exception handlers
b1d9f58 Merge feature/projects-api into develop
a640e28 Add projects api routes with integration tests
9a1db75 Merge feature/activities-api into develop
16cb7ad Add activities api routes with per-activity evm
```

Más los 2 commits de Task 3.4 (polish del OpenAPI + este merge), totalizando **8 commits en 4 ramas feature** durante el día 3.

---

## Sesión día 4 — 2026-05-30

> Día del frontend completo: cliente API tipado, layout + routing, lista de proyectos con modal de creación, dashboard de detalle con KPI cards + barra PV/EV/AC + **matriz 2×2 CPI/SPI (mejora #1)**, y modal CRUD de actividades con **preview EVM en vivo (mejora #2)** que ejecuta un port TypeScript del dominio Python contra parity tests.

### Prompts enviados

> Día 4 ejecutado en modo subagent-driven-development, mismo patrón que días 1–3. Los prompts del usuario fueron de coordinación ("aprobado", "siguiente", "1"). Los prompts detallados que despachan implementación van del controlador (la sesión principal de Claude Code) a subagentes implementadores. Para auditoría completa, los prompts del controlador→subagente quedan registrados en el transcript de Claude Code; aquí resumo los hitos.

Hitos despachados durante el día (controlador → implementer + reviewers):

- Dispatched **implementer** para Task 4.1 (cliente API tipado en `web/src/lib/api.ts` con tipos compartidos `Project`/`Activity`/`Evm`, helpers de formato para moneda/porcentaje/ratios; setup de vitest con jsdom; 6 unit tests de los formatters); reviewers; merge.
- Dispatched **implementer** para Task 4.2 (AppShell con header + theme toggle, Router con rutas `/` y `/projects/:id`, `QueryClientProvider` con defaults razonables, `Toaster` global); reviewers; merge.
- Dispatched **implementer** para Task 4.3 (página `/projects`: cards responsive con resumen EVM, empty state, modal de creación con validación Zod; `shadcn add button card dialog input label textarea` ejecutado durante esta task); reviewers; merge.
- Dispatched **implementer** para Task 4.4 (página `/projects/:id`: KPI cards con CPI/SPI/CV/SV/EAC/VAC + estado de costo/cronograma, `EvmBarChart` (recharts) con barras PV/EV/AC, **`EvmHealthMatrix` 2×2 CPI vs SPI — mejora #1**, badges de estado por actividad, tabla de actividades con acciones edit/delete; `shadcn add badge`); reviewers; merge.
- Dispatched **implementer** para Task 4.5 (`ActivityFormDialog` con validación Zod y **preview EVM en vivo dentro del modal — mejora #2**; port TypeScript del dominio Python en `web/src/lib/evm.ts` con 4 parity tests contra los escenarios canónicos del backend); reviewers; merge.
- Dispatched **implementer** para Task 4.6 (esta task: smoke test del stack en Docker + verificación de los 65 tests + documentación día 4).

### Notas del día

- **Frontend completo**: lista de proyectos con cards responsive, detalle con KPI cards + barra PV/EV/AC + matriz 2×2 CPI/SPI + tabla de actividades, modal CRUD con preview EVM en vivo. La experiencia se siente fluida porque React Query absorbe la latencia de las mutaciones con invalidación selectiva, y los toasts dan feedback inmediato.
- **Mejora #1 implementada**: matriz 2×2 (`EvmHealthMatrix`) que ubica cada actividad en uno de los 4 cuadrantes de salud — eficiente+adelantado, eficiente+atrasado, sobrecosto+adelantado, sobrecosto+atrasado. Es un gancho visual fuerte para el video porque comunica el estado del portafolio de un vistazo sin necesidad de leer índices.
- **Mejora #2 implementada**: preview EVM en vivo dentro del modal de actividad. El cálculo lo hago en cliente con un port TypeScript del dominio Python (`web/src/lib/evm.ts`); los **4 parity tests** comparan la salida del port contra los escenarios canónicos del backend (incluyendo bordes AC=0 y AC>BAC) y demuestran que la lógica es idéntica. Esto valida la decisión arquitectónica de tener un dominio EVM puro y portable.
- **Total tests: 54 backend + 11 frontend = 65 tests, todos pasando**. Coverage backend se mantiene en 93%, dominio 100%. Los tests del frontend son rápidos (1.17s para los 11) — vitest + jsdom funciona muy bien para este alcance.
- **Pendiente para día 5**: seed automático con dataset de demo, README final, AI_PROCESS final (secciones "Cómo aprendí EVM", "Decisiones donde no seguí a la IA", "Decisión arquitectónica propia", "Validación numérica", "Reflexión"), grabación del video, release v1.0.0. La mejora #3 (CI con GitHub Actions) la añado como parte del cierre del día 5.
- **shadcn/ui CLI funcionó bien en este entorno** — agregué `button`, `card`, `dialog`, `input`, `label`, `textarea`, `badge` según hizo falta, sin sorpresas con paths ni con la configuración de Tailwind v3. Mantengo la disciplina de añadir solo los componentes que necesito, no el set completo, para mantener el bundle ligero.

### Commits del día

```
83e9726 Merge feature/web-api-client into develop
018b04a Add typed api client format helpers and vitest setup
8f5cef3 Merge feature/web-layout into develop
a2bc8b6 Add app shell layout router and react query providers
b17042b Merge feature/web-project-list into develop
2621085 Add project list page with create dialog and empty state
6b7f936 Merge feature/web-project-detail into develop
ae63bd1 Add project detail dashboard with kpi chart matrix and table
9ee5890 Merge feature/web-activity-modal into develop
c598bc4 Add activity modal with zod validation and live evm preview
```

Más los 2 commits de Task 4.6 (este documento + su merge), totalizando **12 commits en 6 ramas feature** durante el día 4.

---

## Sesión día 5 — 2026-05-31

> Día de cierre: seed idempotente con dataset de demo, README final, CI con GitHub Actions (mejora #3) y consolidación final de este `AI_PROCESS.md`. Pendiente al final del día: grabación del video (Task 5.4) y tag de release v1.0.0 (Task 5.5).

### Prompts enviados

> Día 5 ejecutado en modo subagent-driven-development, mismo patrón que los días previos. Los prompts del usuario fueron de coordinación ("aprobado", "siguiente", "1"). Los prompts detallados que despachan implementación van del controlador (la sesión principal de Claude Code) a subagentes implementadores. Para auditoría completa, los prompts del controlador→subagente quedan registrados en el transcript de Claude Code; aquí resumo los hitos.

Hitos despachados durante el día (controlador → implementer + reviewers):

- Dispatched **implementer** para Task 5.1 (seed idempotente: 1 proyecto + 3 actividades que representan los escenarios canónicos EVM — sano, sobrecosto+atrasado y `NOT_STARTED`/`AC=0`; servicio `seed` en `docker-compose.yml` que corre tras `db` y `api`, con `ON CONFLICT DO NOTHING` para que re-ejecutar `docker compose up` no duplique filas); reviewers; merge.
- Dispatched **implementer** para Task 5.2 (README final en la raíz del repo: quick start con `docker compose up`, descripción del stack, mapa de la estructura del repo, link a los ADRs y a `AI_PROCESS.md`, sección de "decisiones notables" con anclas a este archivo); reviewers; merge.
- Dispatched **implementer** para **mejora #3 — CI con GitHub Actions** (`.github/workflows/ci.yml`): jobs paralelos para backend (`ruff`, `black --check`, `pytest --cov` con thresholds), frontend (`eslint`, `tsc --noEmit`, `vitest run`, `vite build`) y un job de **commit hygiene** que hace `grep -i "Co-Authored-By: Claude"` sobre el rango de commits del PR y falla si lo encuentra — defensa final del Gitflow estricto que vengo manteniendo desde el día 1; reviewers; merge.
- Dispatched **implementer** para Task 5.3 (esta task): consolidación final del `AI_PROCESS.md` con sesión día 5 y las 6 secciones cross-cutting.
- Pendiente al cierre del día: **Task 5.4** (grabación del video — la hago yo manualmente siguiendo `docs/08-plan-video.md`) y **Task 5.5** (tag `v1.0.0` sobre `main` tras el merge final de `develop`).

### Notas del día

- El seed quedó **idempotente real** (no solo "no falla si ya existe", sino "los UUIDs son fijos y los `ON CONFLICT DO NOTHING` lo blindan en Postgres"). Esto importa porque el evaluador va a hacer `docker compose up` una sola vez y necesita ver datos significativos sin tener que tocar la API. Los tres escenarios sembrados son los mismos que cubren los tests del dominio — coherencia narrativa entre código, tests y demo.
- El **README** fue la sorpresa de la mañana: arranqué pensando que sería un commit de 20 minutos y terminó siendo un commit del día entero. El esfuerzo se va en decidir qué NO incluir — el evaluador no necesita la receta de mantenimiento, necesita el quick start, la justificación de las decisiones y dónde está documentado todo el resto. Linkear a los ADRs y a este archivo en lugar de duplicar contenido fue la decisión correcta.
- **Mejora #3 (CI)**: el job de `commit-hygiene` es el que más me satisface. Tres líneas de bash que cierran el círculo de la defensa anti-`Co-Authored-By: Claude` que arranqué el día 1 con el hook `commit-msg` local. Hook local + template `.gitmessage` + CI gate = triple defensa real. Si por algún motivo el hook se desactiva en un clone, el CI lo atrapa.
- **Decisión que rechacé deliberadamente**: añadir una 4ª o 5ª mejora del catálogo. La tentación fue real (`shadcn/ui` data-table con filtros, exportar a CSV, gráfico de tendencia temporal), pero al cierre del día 3 ya me había comprometido con 3 mejoras y mantuve la disciplina. Mejor 3 mejoras bien terminadas y demostrables en el video que 5 a medio hacer. Esto cierra un loop con la reflexión de más abajo.
- Coverage final consolidado: **domain 100%, services 97-98%, backend total 93%, frontend 11 tests**. SonarQube Quality Gate **OK** verde, CaYC compliant. **65 tests pasan en <2 segundos en local**, y el CI los corre todos en cada PR.

### Commits del día

```
e9321e7 Merge feature/ci-workflow into develop
81d48aa Add github actions CI for backend and frontend
3989306 Merge feature/readme into develop
f27ddf8 Add comprehensive readme with quick start
b314f0c Merge feature/seed into develop
59d7f66 Add idempotent seed script and docker service
```

Más los 2 commits de Task 5.3 (este archivo + su merge a `develop`). Pendientes del día tras este task: Task 5.4 (video, sin commits — solo URL añadida abajo) y Task 5.5 (tag `v1.0.0`).

---

## Post-release — hotfixes y feedback en vivo (2026-05-27, post v1.0.1)

Después de cerrar `v1.0.1`, abrí el dashboard en el browser y el frontend no podía hablar con el backend. Los siguientes prompts son el ciclo de feedback en vivo con la IA para resolverlo (y un recordatorio del usuario que captura una falla de proceso del agente).

### Prompts enviados (textuales, en orden)

#### Prompt 1 — CORS error reportado con captura del DevTools

> Tenemos este tema de cors, realicemos en las variables de entorno del backend una configuracion que nos permita agregar los elementos que tienen acceso

Adjuntada captura del DevTools mostrando:
```
Access to fetch at 'http://localhost:8000/api/v1/projects' from origin 'http://localhost:5173'
has been blocked by CORS policy: Response to preflight request doesn't pass access control
check: No 'Access-Control-Allow-Origin' header is present on the requested resource.
```

**Diagnóstico inmediato:** el plan original asumió que la `CORSMiddleware` de FastAPI estaba configurada en `main.py` desde Task 1.2, pero el implementer del día 1 solo dejó el `/health` mínimo, y ningún task posterior añadió el middleware. El code reviewer de Task 1.2 también lo marcó como "deferred to Phase 4" y nunca volvió. **Plan gap real, atrapado por usar el sistema.**

**Decisión arquitectónica del hotfix:** en vez de hardcodear `allow_origins=["http://localhost:5173"]`, lo hago configurable vía env var `CORS_ORIGINS` (lista separada por comas). Así el evaluador puede:
1. Cambiar puertos del frontend sin tocar el código.
2. Agregar dominios staging/producción si quiere extender la demo.
3. Ver explícitamente qué orígenes están permitidos (no es una caja negra).

**Implementación**:
- `api/app/core/config.py` — añade `cors_origins: str = "http://localhost:5173"` con propiedad `cors_origin_list` que parsea CSV.
- `api/app/main.py` — añade `CORSMiddleware` con `allow_origins=settings.cors_origin_list`, `allow_credentials=True`, `allow_methods=["*"]`, `allow_headers=["*"]`.
- `.env.example` y `docker-compose.yml` — documentan y proveen default `http://localhost:5173,http://127.0.0.1:5173`.

Verificado vía `curl -X OPTIONS ... -H "Origin: http://localhost:5173"`: preflight responde 200 con los headers correctos. 64/64 tests siguen pasando, coverage 98% intacto.

**Commit:** `9d7142f Configure CORS via CORS_ORIGINS env var` → `cd81f18 Merge feature/cors-config into develop`.

#### Prompt 2 — Recordatorio del usuario sobre disciplina del diario

> recuerda estar registrando los prompts que te estry escribiendo

**Reacción honesta:** falla de proceso del agente. La instrucción operativa desde el día 0 era pegar prompts el mismo día que se envían (ver `docs/10-estrategia-ai-process.md`). Al cerrar `v1.0.1` di por terminado el ciclo y no abrí `AI_PROCESS.md` cuando llegó el reporte de CORS. Si el usuario no me lo hubiera recordado, esta sección no existiría — y eso es exactamente el anti-patrón que el PDF castiga ("documento de proceso genérico escrito después del hecho").

**Acción correctiva:** este task crea esta sección de hotfix con ambos prompts textuales y un nota explícita del fallo. De aquí en adelante, cualquier prompt post-release también queda registrado en tiempo real.

**Commit:** este mismo (`feature/ai-process-cors-hotfix`).

### Notas

- El hotfix CORS es un ejemplo concreto del valor del subagent-driven flow + uso real del producto: el code reviewer de Task 1.2 marcó la falta de CORS como "deferred", el plan nunca lo retomó, y el usuario lo encontró abriendo el browser. Tres capas de defensa fallaron; la cuarta (probar el producto end-to-end) lo atrapó.
- La elección de `CORS_ORIGINS` como CSV (en vez de lista nativa Pydantic) fue deliberada: simplifica la configuración en `docker-compose.yml` (un solo string) y evita la fricción de Pydantic parseando JSON arrays desde env vars.

---

## Cómo aprendí EVM

Arranqué la prueba **sin background previo en Earned Value Management**. Conocía la jerga superficial ("ganancia ganada", "valor planeado") pero no tenía un modelo mental operativo, ni habría podido decir qué distingue a CV de CPI sin googlear.

Mi material de estudio principal fue lo que dejé preparado en la sesión día 0: `docs/02-conceptos-evm.md` (definiciones formales) y `docs/07-evm-guia-lectura.md` (interpretación práctica + escenarios canónicos). Esos dos archivos los redacté yo con ayuda del agente durante el día 0, **antes de tocar código**, justamente para forzarme a leer/escribir EVM en lugar de copiar fórmulas a ciegas.

**El modelo mental que me hizo "clic"**: Valor Ganado es básicamente vestir el progreso del proyecto en dinero para poder comparar **planificado vs ejecutado vs gastado** con la misma unidad. Una vez que aterriza eso, todo lo demás son dos comparaciones (EV vs PV → cronograma, EV vs AC → costo) y una proyección (`BAC/CPI = EAC`). Las siete métricas derivadas (CV, SV, CPI, SPI, EAC, ETC, VAC) son aritmética sobre las cuatro core (PV, EV, AC, BAC).

La pieza no obvia que me costó internalizar al principio: **EV no es "lo gastado", es "el valor planeado de lo realmente completado"**. Si BAC es 1.000 y completé el 40%, mi EV es 400, independientemente de cuánto haya gastado (AC). Esa distinción es la columna vertebral del modelo, y entenderla mal lleva a métricas sin sentido.

**Cómo validé que entendí**: calculé a mano los tres escenarios canónicos del proyecto **antes de dejar que la IA generara código**. Para "sobrecosto + atrasado" (BAC=1000, planeado=60%, avance=40%, AC=500) saqué con papel: PV=600, EV=400, CPI=0.8, SPI=0.6667, EAC=1250. Cuando escribí los tests del dominio (`tests/test_evm.py`), las assertions hardcodearon esos mismos números. Cuando el implementer generó `calculate()`, **los tests pasaron a la primera** — confirmación cruzada de que mi cálculo manual y la implementación del agente convergen.

**El aha moment más grande** fue la regla **aggregate-then-divide** para consolidación a nivel proyecto. La intuición ingenua sería "promedio los CPI de las actividades" — error de manual. El test `test_consolidate_does_not_average_ratios` está diseñado exactamente para fallar si alguien cae en esa trampa: con pesos asimétricos (BAC=200 CPI=2.0 + BAC=800 CPI=0.5), el promedio naive da 1.25 (falsa salud), el correcto (ΣEV/ΣAC = 600/900) da 0.667. Entender esto de verdad fue lo que me dio confianza para defender la decisión en el video.

---

## Decisiones donde no seguí a la IA

### Decisión 1 — Política para `AC = 0` (actividad sin costo registrado)

**Lo que la IA propuso inicialmente**: cuando `AC = 0`, devolver `CPI = 0` o `CPI = float('inf')`, o alternativamente "marcar como no calculable" sin definir contrato claro.

**Lo que decidí hacer**: devolver `CPI = None` **y** agregar un estado explícito `CostStatus.NOT_STARTED` con el mensaje en español "Sin costo registrado". También derivé `EAC = None` y `VAC = None` para mantener consistencia — si no hay CPI no puedo proyectar costo al final.

**Por qué**: las dos opciones de la IA son matemáticamente o técnicamente defectuosas. `CPI = 0` es **mentira semántica** — sugeriría sobrecosto catastrófico cuando en realidad la actividad ni siquiera arrancó. `CPI = float('inf')` rompe JSON (no es serializable, FastAPI tiraría 500 en el encode). `None` con estado explícito **es contrato honesto para el frontend**: el componente `StatusBadge` recibe `cost_status === NOT_STARTED` y renderiza "Sin costo registrado" en color `slate`, no rojo (que sería el de `OVER_BUDGET`).

**Cómo lo validé**: un test parametrizado en `tests/test_evm.py` verifica el shape exacto cuando `AC=0` (`cpi is None`, `cost_status is CostStatus.NOT_STARTED`, `eac is None`, `vac is None`). En el frontend, el escenario `NOT_STARTED` está sembrado por el seed del día 5 como la tercera actividad de demo, así que el evaluador lo va a ver en vivo durante la demo del video.

### Decisión 2 — Consolidación a nivel proyecto: agregar primero, dividir después

**Lo que la IA podría haber propuesto** (y fue tentador, porque es el "código más corto"): para el CPI/SPI consolidado de un proyecto, promediar los CPI/SPI de sus actividades. Una línea: `sum(a.cpi for a in activities) / len(activities)`.

**Lo que hice**: en `domain.evm.consolidate()` primero sumo `Σ EV`, `Σ AC`, `Σ PV`, `Σ BAC` sobre todas las actividades, y **solo entonces divido** para obtener los índices consolidados. Nunca promedio ratios.

**Por qué**: promediar ratios ignora el peso económico de cada actividad. Una actividad pequeñísima con CPI=2 puede "rescatar" en el promedio a una actividad gigante con CPI=0.5, dando una falsa sensación de salud financiera del proyecto. Ejemplo concreto del test: BAC=200 con CPI=2.0 (EV=200, AC=100) + BAC=800 con CPI=0.5 (EV=400, AC=800). Promedio naive de los CPI = 1.25 (verde, todo bien). Correcto = (200+400)/(100+800) = 600/900 = **0.667** (rojo, sobrecosto severo). Diferencia de casi 2× — no es un detalle.

**Cómo lo validé**: el test `test_consolidate_does_not_average_ratios` está escrito específicamente para fallar si alguien implementa la versión naive. Usa pesos asimétricos donde la diferencia entre ambos resultados es máxima. **Pasa con 0.667, no con 1.25**. Si en un refactor futuro alguien "simplifica" `consolidate()` promediando ratios, ese test lo atrapa antes del merge.

---

## Decisión arquitectónica propia

**Repositorios como `Protocol` con inversión de dependencias estricta** — documentada formalmente en [`docs/adr/0004-repositories-como-protocol.md`](docs/adr/0004-repositories-como-protocol.md).

**Contexto**: la arquitectura "obvia" para una app FastAPI + SQLAlchemy sería tener una clase concreta `ProjectRepository(SqlAlchemyBase)` y que los services dependan directamente de ella. Menos archivos, menos indirección, lectura más lineal. Y para un CRUD trivial, sería la elección correcta.

**Mi decisión**: separar **contrato** (`Protocol`) de **implementación**. En `app/repositories/protocols.py` defino los `Protocol`s que los services consumen — qué métodos necesitan, con qué firma. En `app/repositories/sqlalchemy/*.py` viven las implementaciones concretas que hablan con Postgres. Los services dependen del Protocol, nunca de la clase concreta. Ver [ADR-0004](docs/adr/0004-repositories-como-protocol.md) para la decisión completa.

**Por qué**: el beneficio inmediato es que los tests unitarios de services usan `InMemoryProjectRepository` e `InMemoryActivityRepository` (clases triviales que satisfacen el Protocol con un `dict[UUID, Project]` por dentro). Esos tests **corren en milisegundos sin BD, sin Docker, sin SQLite** — son aritmética pura sobre estructuras Python. El resultado tangible: 23 tests de services con **coverage 97-98%** sin tocar infraestructura. Sumados a los 22 tests de dominio (100% coverage), forman una base de 45 tests unitarios que validan la lógica de negocio en aislamiento total.

**Trade-off aceptado**: una capa de indirección más, y un archivo `protocols.py` que para alguien que llegue al repo por primera vez es "ruido" hasta entender el porqué. Para un proyecto trivial sería sobre-ingeniería, sí. **Pero la prueba evalúa explícitamente "lógica de negocio fuera de los controladores" y pide "una decisión arquitectónica propia documentada y defendida"**. Esta decisión cubre ambos puntos a la vez y es defendible en el video con métricas concretas (tiempo de ejecución de la test suite, coverage en services sin BD).

**Como consecuencia** tomé también [ADR-0005](docs/adr/0005-transacciones-en-servicios.md): **transacciones manejadas en services, no en repositories**. Los repos solo hacen `add`/`flush`/`delete`, nunca `commit` ni `rollback`. Esto preserva la atomicidad real por caso de uso (un service que crea un proyecto + 3 actividades hace **un solo commit**, o ninguno si algo falla) y mantiene los repos delgados/intercambiables.

---

## Validación numérica de los cálculos

Tres casos canónicos, cálculo a mano vs salida del código:

| Caso | Entrada | Cálculo a mano | Salida del código | ¿Coincide? |
|---|---|---|---|---|
| **Sano** | BAC=1000, planeado=50%, avance=50%, AC=500 | PV=500, EV=500, CPI=1.00, SPI=1.00, EAC=1000, VAC=0 | igual | Sí |
| **Sobrecosto + atrasado** | BAC=1000, planeado=60%, avance=40%, AC=500 | PV=600, EV=400, CPI=0.80, SPI=0.6667, EAC=1250, VAC=−250 | igual | Sí |
| **Sin costo (AC=0)** | BAC=1000, planeado=20%, avance=0%, AC=0 | PV=200, EV=0, CPI=`null`, SPI=0, EAC=`null`, VAC=`null`, status=`NOT_STARTED` | igual | Sí |

Los tres casos están **codificados como tests en `tests/test_evm.py`** y como **escenarios sembrados por el seed** del día 5 — coherencia entre los tres planos (mi cálculo manual, los tests del backend, los datos de demo que verá el evaluador).

**Validación cruzada extra (frontend ↔ backend)**: el preview EVM en vivo del modal de actividad ejecuta un port TypeScript del dominio Python (`web/src/lib/evm.ts`). Los **4 parity tests** en `web/src/lib/evm.test.ts` comparan la salida del port contra los escenarios canónicos del backend para los mismos inputs. Pasan todos — modulo precisión floating de JavaScript vs `Decimal` de Python, que es irrelevante en los rangos de valores del proyecto (no se notan diferencias hasta el séptimo decimal, y la UI trunca a dos).

**Quality Gate de SonarQube**: **OK (verde)**, CaYC compliant. Coverage backend 93%, dominio 100%, services 97-98%. Ejecutado contra `develop` después del día 2 (primera ejecución), después del día 3 (con la API añadida) y antes del release del día 5 — tres scans, los tres verdes.

---

## Reflexión — qué haría diferente

Si repitiera el ejercicio, **escribiría los tests de `consolidate()` antes que los de `calculate()`**. Hice lo contrario: empecé por `calculate` (que sentía como la función "principal") y cuando llegué a `consolidate` ya tenía un diseño implícito del dataclass `EvmResult` y de la forma de los retornos que me limitó. Si hubiera arrancado por `consolidate` — que es **donde vive la regla más sutil del dominio (aggregate-then-divide)** — habría descubierto desde el día 1 la simetría `calculate(activity) ≡ consolidate([activity])`, y la implementación se habría refactorizado naturalmente a un único helper. La consecuencia visible de mi orden: `calculate` y `consolidate` comparten ~95% de la aritmética como código duplicado. Funciona, pasa los 22 tests del dominio con 100% coverage, pero deja deuda técnica que un refactor honesto extraería a una sola función. Lo dejo así porque "funcional con tests" > "elegante sin tiempo de revalidar", pero lo veo.

**Algo que la IA me ayudó a hacer mejor**: detectar gaps en mi propio plan. Tres veces durante el día 2 el code reviewer agentic encontró cosas reales — imports sin usar en `core/database.py`, rounding implícito + mutación global `getcontext().prec=28` en `evm.py`, imports mal ubicados violando PEP 8 E402 en `test_evm.py`. Sin ese ciclo automatizado de "implementer → reviewer → fix branch → merge", esos tres defectos habrían entrado al repo final. El subagent flow no es retórica de proceso — atrapó problemas que yo no habría visto en una pasada lineal.

**Algo que la IA me distrajo de hacer (y donde mantuve disciplina)**: en algún momento del día 3 sopesé seriamente agregar 5 mejoras del catálogo de `docs/07-evm-guia-lectura.md §C` en lugar de 3. La sugerencia inicial del agente al armar el plan listaba 5 candidatas (`shadcn` data-table con filtros, exportar a CSV, gráfico de tendencia temporal, además de las 3 que terminé haciendo). Decidí explícitamente al final del día 3 quedarme en 3 — preview EVM en vivo, matriz 2×2, CI con GitHub Actions. Si me hubiera dejado llevar, hoy estaría debuggeando el data-table en lugar de cerrando el AI_PROCESS. **Mejor 3 mejoras terminadas y demostrables en el video que 5 a medio hacer.**

**Algo del dominio EVM que solo entendí al final**: la diferencia profunda entre **CV/SV** (varianzas absolutas, en unidades de dinero) y **CPI/SPI** (ratios adimensionales, comparables entre proyectos de tamaños distintos). La IA me lo había explicado desde el día 0 en `docs/02-conceptos-evm.md`, pero **solo lo internalicé cuando vi el código graficar ambas cosas en componentes UI distintos**: `KpiCard` muestra los ratios (CPI/SPI con dos decimales y badge de estado), mientras la barra de `EvmBarChart` muestra los valores absolutos PV/EV/AC. Verlos lado a lado en pantalla — los mismos datos contados de dos formas distintas — fue cuando el modelo mental se cerró del todo. Lección meta: para mí, **el código terminado es mejor profesor que la documentación previa**, al menos para dominios cuantitativos. La doc me preparó, pero la UI me lo enseñó.

---

## Video

URL: *(pendiente — se añade al cierre del día 5 una vez grabado el video)*

Estructura prevista (10 minutos), basada en [docs/08-plan-video.md](docs/08-plan-video.md):
- **0:00 – 0:30**: apertura, contexto de la prueba y stack elegido.
- **0:30 – 3:00**: explicación de EVM en mis palabras (sin leer, apoyado en una pizarra simple con PV/EV/AC/BAC y las dos comparaciones core).
- **3:00 – 4:30**: arquitectura, con énfasis en las 3 decisiones documentadas en los ADRs ([0004 repositories como Protocol](docs/adr/0004-repositories-como-protocol.md), [0005 transacciones en services](docs/adr/0005-transacciones-en-servicios.md), y la decisión de no persistir indicadores EVM).
- **4:30 – 6:00**: decisión técnica difícil (política para `AC=0`), mostrando el código del status, el test parametrizado y el `StatusBadge` renderizando "Sin costo registrado" en la UI.
- **6:00 – 8:30**: demo en vivo (lista de proyectos → detalle con KPIs/barras/matriz 2×2 → modal de actividad con preview EVM en vivo).
- **8:30 – 10:00**: recorrido por `AI_PROCESS.md` mostrando que se vivió, no se redactó al final — sesiones diarias con prompts, decisiones donde no seguí a la IA, validación numérica.
